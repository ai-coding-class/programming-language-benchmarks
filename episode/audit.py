"""Recheck saved answers, inputs, complete schedule and statistics after download."""
import ast
import csv
import hashlib
import json
from pathlib import Path
import statistics
import sys

from oracles import trial_division
from prime_workers import DRIVER, WORKERS
from protocol import (FOCUS, LONG, LUA, ROOT, ROUNDS, SHUFFLE_SEED, STEPS, cases,
                      parse, schedule, sources, timeout_for)

sys.path.insert(0, str(ROOT))
import pilot


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify_rows(rows, labels, mode, inputs):
    series = {}
    for r, pos, key in schedule(labels, mode):
        row = next(rows, None)
        require(row is not None, 'Incomplete session')
        label, job, method = key
        require((row['round'], row['position']) == (r, pos), 'Position mismatch')
        require((row['worker'], row['workload'], row['method']) == key, 'Schedule mismatch')
        warmed = method == 'warmed_work'
        inner = parse(row['stdout'], inputs[job][1], 5 if warmed else 1, verify_only=label=='COBOL')
        require(inner == [*row['warmup_ns'], row['in_process_ns']], 'Internal clock mismatch')
        require(type(row['wall_ns']) is int and row['wall_ns'] > 0, 'Wall clock')
        require(row['timeout_s'] == timeout_for(label, job), 'Timeout')
        require(row['ns'] == (inner[-1] if warmed else row['wall_ns']), 'Timing boundary')
        require(len(row['load']['load_average_1_5_15m']) == 3, 'Missing host load')
        series.setdefault(key, []).append(row['ns']/1e6)
    require(next(rows, None) is None, 'Extra measurement')
    require(len(series) == 262 and all(len(v) == ROUNDS[mode] for v in series.values()), 'Coverage')
    require({name for name, job, _ in series if job == 'loop_'+str(LONG[mode])} == set(FOCUS), 'Long loop')
    return series


def verify_summary(path, series):
    pending = dict(series)
    with path.open() as f:
        for row in csv.DictReader(f):
            values = pending.pop((row['worker'],row['workload'],row['method']))
            require(int(row['n']) == len(values) == 7, 'Round count')
            q1, median, q3 = statistics.quantiles(values, method='inclusive')
            for key, value in [('median',median),('q1',q1),('q3',q3),('min',min(values)),('max',max(values))]:
                require(abs(float(row[key+'_ms'])-value)<1e-7, 'Incorrect '+key)
    require(not pending, 'Missing summary rows')


def audit(out, mode):
    def load(name):
        return json.loads((out/name).read_text())
    info = load('inputs.json')
    verify = load('verification.json')
    control = load('study.json')
    require(control['mode'] == mode and control['shuffle_seed'] == SHUFFLE_SEED, 'Wrong protocol')
    require(control['sources'] == sources(), 'Episode source mismatch')
    require(control['prime_workers'] == {k:list(v) for k,v in WORKERS.items()}
            and control['driver'] == DRIVER and control['table_variants'] == list(LUA), 'Prime workers')
    require(len(control['threads']) == 4 and set(control['threads'].values()) == {'1'}, 'Thread controls')
    required = {'pilot.py','pixi.lock','pixi.toml','run-linux.sh','kernels.c','kernels.h',
                'worker.c','worker.py','worker.mjs'}
    required.update(str(f.relative_to(ROOT)) for f in (ROOT/'matrix').iterdir()
                    if f.is_file() and f.suffix != '.md' and not f.name.startswith('.'))
    require(required <= set(info['sources']), 'Missing pilot source')
    for filename, digest in info['sources'].items():
        file = (ROOT/filename).resolve()
        require(ROOT in file.parents and hashlib.sha256(file.read_bytes()).hexdigest() == digest,
                'Pilot source mismatch '+filename)
    labels = verify['approved']
    tree = ast.parse((ROOT/'matrix/run.py').read_text())
    registry = [node.args[0].value for node in ast.walk(tree) if isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name) and node.func.id == 'register']
    require(labels == registry and len(set(labels)) == 53 and not verify['errors']
            and set(labels) == set(verify['tools']), 'Incomplete tools')
    data = pilot.make_fixture()
    require(info['fixture_sha256'] == hashlib.sha256(data).hexdigest(), 'Input hash')
    inputs = cases(mode, pilot.report_oracle(data))
    require(control['cases'] == inputs and info['cases'] == {k:inputs[k] for k in ('loop','report')},
            'Expected answer mismatch')
    require(dict(tuple(map(int,s.split())) for s in control['reference'].splitlines()) == STEPS
            and pilot.loop_oracle(pilot.STEPS,pilot.SEED) == STEPS[pilot.STEPS], 'Reference mismatch')
    targets = {(label,n):ans for n,ans in trial_division().items() for label in FOCUS}
    for row in map(json.loads,(out/'prime-checks.jsonl').read_text().splitlines()):
        n = row['limit']
        parse(row['stdout'], targets.pop((row['worker'],n)), 5 if n==1000000 else 1, verify_only=n<1000000)
    require(not targets, 'Missing prime cases')
    with (out/'samples.jsonl').open() as f:
        series = verify_rows(map(json.loads, f), labels, mode, inputs)
    require('load_average_1_5_15m' in load('after.json') and not (out/'failure.json').exists(), 'Failure')
    if mode == 'measure':
        verify_summary(out/'summary.csv', series)
    else:
        require(not (out/'summary.csv').exists(), 'Unexpected rehearsal rankings')
    print(mode, 'passed:', len(series), 'series,', sum(map(len,series.values())), 'measurements.')


if __name__ == '__main__':
    audit(Path(sys.argv[1]), sys.argv[2])
