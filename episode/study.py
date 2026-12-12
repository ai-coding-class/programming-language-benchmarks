"""One shuffled schedule for the original matrix, longer recurrence and prime challenge."""
import csv
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
from time import perf_counter_ns

from oracles import trial_division
import prime_workers
from protocol import (FOCUS, LUA, ROOT, SHUFFLE_SEED, STEPS, cases, parse, schedule,
                      sources, timeout_for)

sys.path.insert(0, str(ROOT))
import pilot


def save(path, value):
    with path.open('x') as f:
        print(json.dumps(value, indent=2), file=f)


def verify_primes(out):
    if set(FOCUS) != set(prime_workers.WORKERS):
        raise ValueError('Prime registry mismatch')
    prime_workers.build(out)
    answers = trial_division()
    with (out/'prime-checks.jsonl').open('x') as log:
        for label in FOCUS:
            command = shlex.split(prime_workers.WORKERS[label][0])
            for limit, expected in answers.items():
                calls = 5 if limit == 1000000 else 1
                stdout = subprocess.check_output([*command, str(limit), str(calls)],
                                                 timeout=60, text=True)
                parse(stdout, expected, calls, verify_only=limit < 1000000)
                print(json.dumps(dict(worker=label, limit=limit, stdout=stdout)), file=log, flush=True)
            print('Sieve verified:', label, flush=True)


def execute(key, tools, inputs):
    label, job, method = key
    warmed = method == 'warmed_work'
    count = 5 if warmed else 1
    args, expected = inputs[job]
    if label == 'Luau (module input)' and job == 'report':
        args = ['report', 'data']
    program = prime_workers.WORKERS[label][0] if job == 'primes' else tools[label]['command']
    command = [*shlex.split(program), *args, str(count)]
    timeout = timeout_for(label, job)
    start = perf_counter_ns()
    stdout = subprocess.check_output(command, timeout=timeout, text=True)
    wall = perf_counter_ns() - start
    durations = parse(stdout, expected, count, verify_only=label == 'COBOL')
    return dict(worker=label, workload=job, method=method, wall_ns=wall,
                ns=durations[-1] if warmed else wall, in_process_ns=durations[-1],
                warmup_ns=durations[:-1], stdout=stdout, timeout_s=timeout)


def main(out, mode):
    os.chdir(ROOT/'.tools/build')
    verify = json.loads((out/'verification.json').read_text())
    labels = verify['approved']
    if len(set(labels)) != 53 or len(labels) != 53 or verify['errors'] or not set(FOCUS) <= set(labels):
        raise ValueError('Incomplete verification, see verification.json')
    inputs = cases(mode, pilot.report_oracle(Path('data.tsv').read_bytes()))
    subprocess.run(['clang', '-std=c17', '-O3', '../../episode/loop_reference.c',
                    '-o', 'reference'], check=True)
    ref = subprocess.check_output(['./reference'], text=True)
    if dict(tuple(map(int, line.split())) for line in ref.splitlines()) != STEPS:
        raise ValueError('Loop reference mismatch')
    save(out/'study.json', dict(mode=mode, sources=sources(), cases=inputs, reference=ref,
        prime_workers=prime_workers.WORKERS, driver=prime_workers.DRIVER,
        table_variants=LUA, shuffle_seed=SHUFFLE_SEED,
        threads={k:os.environ[k] for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS',
                                          'JULIA_NUM_THREADS','GOMAXPROCS']}))
    verify_primes(out)
    series = {}
    with (out/'samples.jsonl').open('x') as log:
        for r, pos, key in schedule(labels, mode):
            if pos == 1:
                print('Round', r, flush=True)
            load = pilot.condition()
            try:
                row = execute(key, verify['tools'], inputs)
            except Exception as exc:
                save(out/'failure.json', dict(round=r, position=pos, key=key, error=str(exc)))
                raise
            row.update(round=r, position=pos, load=load)
            print(json.dumps(row), file=log, flush=True)
            series.setdefault(key, []).append(row['ns'])
    save(out/'after.json', pilot.condition())
    if mode == 'measure':
        with (out/'summary.csv').open('x') as f:
            writer = csv.writer(f)
            writer.writerow(['worker','workload','method','n','median_ms','q1_ms','q3_ms','min_ms','max_ms'])
            for key, values in sorted(series.items()):
                stats = pilot.summary(values)
                writer.writerow([*key, len(values), *[stats[k+'_ns']/1e6 for k in ('median','q1','q3','min','max')]])


if __name__ == '__main__':
    main(Path(os.environ['OUT']).resolve(), sys.argv[1])
