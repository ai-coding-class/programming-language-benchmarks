#!/usr/bin/env python3
"""Build and run the AI Coding Classroom language benchmark pilot."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import random
import shlex
import shutil
import statistics
import subprocess
import sys
import tempfile
from time import perf_counter_ns

ROOT = Path(__file__).resolve().parent
C_FLAGS = ('-std=c17', '-O3', '-Wall', '-Wextra', '-Werror')
STEPS = 1_000_000
SEED = 0x12345678
ROWS = 100_000
SHUFFLE_SEED = 20261205


def loop_oracle(steps, state):
    """Use division to express the rotation, independently of the workers."""
    limit = 2 ** 32
    checksum = 0
    for index in range(steps):
        high, low = divmod(state, 2 ** 27)
        rotated = low * 32 + high
        state = ((rotated ^ index) + 0x9E3779B9) % limit
        checksum ^= state
    return checksum


def report_oracle(data):
    """Use standard splitting and integer parsing as the reference."""
    totals = [[0, 0] for _ in range(64)]
    for row in data.splitlines():
        category, cents = map(int, row.split(b'\t'))
        totals[category][0] += 1
        totals[category][1] += cents
    return totals


def make_fixture():
    data = bytearray()
    for index in range(ROWS):
        digest = hashlib.sha256(index.to_bytes(4, 'big')).digest()
        category = digest[0] % 64
        cents = int.from_bytes(digest[2:6], 'big') % 200001 - 100000
        data.extend(f'{category:02d}\t{cents:+07d}\n'.encode('ascii'))
    return bytes(data)


def check_result(output, expected, sample_count, *, verify_only=False):
    lines = output.splitlines()
    if len(lines) != sample_count:
        raise ValueError(f'expected {sample_count} samples, got {len(lines)}')
    expected_json = json.dumps(expected)
    durations = []
    for line in lines:
        duration, result = json.loads(line)
        if type(duration) is not int or duration < (0 if verify_only else 1):
            raise ValueError(f'invalid duration {duration!r}')
        if json.dumps(result) != expected_json:
            raise ValueError(f'incorrect result: expected {expected_json}, got {result!r}')
        durations.append(duration)
    return durations


def command(args, env=None):
    result = subprocess.run(args, cwd=ROOT, env=env, text=True, capture_output=True, timeout=180)
    if result.returncode:
        raise RuntimeError(f'{shlex.join(args)} exited {result.returncode}: {result.stderr.strip()}')
    return result.stdout.strip()


def worker_samples(program, inputs, expected, count, env, *, verify_only=False):
    args = [*program, *inputs, str(count)]
    start = perf_counter_ns()
    output = command(args, env)
    wall_ns = perf_counter_ns() - start
    try:
        return wall_ns, check_result(output, expected, count, verify_only=verify_only)
    except ValueError as error:
        raise ValueError(f'{shlex.join(args)}: {error}') from error


def verify_workers(workers, directory, env):
    edge = directory / 'edge.tsv'
    edge_bytes = b'63\t-000001\n01\t+000002\n63\t+000001\n00\t+999999\n01\t-999999\n'
    edge.write_bytes(edge_bytes)
    empty = directory / 'empty.tsv'
    empty.write_bytes(b'')
    checks = []
    for steps, seed in ((0, 7), (1, 0), (1, 0xFFFFFFFF), (17, 0), (775, SEED), (1001, 0xFFFFFFFF)):
        inputs = ['loop', str(steps), str(seed)]
        checks.append((inputs, loop_oracle(steps, seed)))
    checks.extend([(['report', str(edge)], report_oracle(edge_bytes)),
                   (['report', str(empty)], report_oracle(b''))])
    for worker in workers.values():
        for inputs, expected in checks:
            worker_samples(worker, inputs, expected, 1, env, verify_only=True)
    return len(checks)


def condition():
    result = {'load_average_1_5_15m': [round(value, 2) for value in os.getloadavg()]}
    if sys.platform == 'darwin':
        result['power_source'] = command(['pmset', '-g', 'ps']).splitlines()[0]
        result['thermal_status'] = command(['pmset', '-g', 'therm']).splitlines()
    return result


def host():
    result = {'architecture': platform.machine(), 'os': platform.system()}
    if sys.platform == 'darwin':
        hardware = json.loads(command(['system_profiler', '-json', 'SPHardwareDataType']))
        profile = hardware['SPHardwareDataType'][0]
        result.update(model=profile['machine_model'], model_name=profile['machine_name'],
                      memory=profile['physical_memory'], chip=profile.get('chip_type', platform.processor()))
        core_counts = profile['number_processors'].removeprefix('proc ').split(':')
        result['total_cores'] = int(core_counts[0])
        if len(core_counts) >= 4:
            result['performance_cores'] = int(core_counts[2])
            result['efficiency_cores'] = int(core_counts[3])
        result['macos'] = command(['sw_vers', '-productVersion'])
        result['macos_build'] = command(['sw_vers', '-buildVersion'])
    elif sys.platform == 'linux':
        result['kernel'] = platform.release()
        result['logical_cpus_visible'] = len(os.sched_getaffinity(0))
        cpuinfo = Path('/proc/cpuinfo')
        if cpuinfo.is_file():
            for line in cpuinfo.read_text().splitlines():
                key, _, value = line.partition(':')
                if key.strip() in ('model name', 'Hardware'):
                    result['cpu_model'] = value.strip()
                    break
        for name in ('cpu.max', 'memory.max'):
            path = Path('/sys/fs/cgroup') / name
            if path.is_file():
                result[name] = path.read_text().strip()
    return result


def summary(samples):
    q1, _, q3 = statistics.quantiles(samples, method='inclusive')
    return {'n': len(samples), 'median_ns': statistics.median(samples), 'q1_ns': q1,
            'q3_ns': q3, 'min_ns': min(samples), 'max_ns': max(samples)}


def measure(workers, cases, rounds, warmups, env):
    order = random.Random(SHUFFLE_SEED)
    methods = ('fresh_process', 'warmed_work')
    schedule = [(worker, case, method) for worker in workers for case in cases for method in methods]
    samples = []
    for round_number in range(1, rounds + 1):
        order.shuffle(schedule)
        for position, (worker, case, method) in enumerate(schedule, 1):
            inputs, expected = cases[case]
            warmed = method == 'warmed_work'
            wall, durations = worker_samples(workers[worker], inputs, expected,
                                             warmups + 1 if warmed else 1, env)
            samples.append({
                'round': round_number, 'position': position, 'worker': worker, 'workload': case,
                'method': method, 'ns': durations[-1] if warmed else wall,
                'in_process_ns': durations[-1], 'warmup_ns': durations[:-1],
            })
    summaries = {}
    for case in cases:
        summaries[case] = {}
        for method in methods:
            summaries[case][method] = {
                worker: summary([sample['ns'] for sample in samples
                                 if (sample['workload'], sample['method'], sample['worker'])
                                 == (case, method, worker)])
                for worker in workers
            }
    return samples, summaries


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify-only', action='store_true')
    parser.add_argument('--output', type=Path, help='Write a new report JSON at this path, or print to stdout.')
    parser.add_argument('--rounds', type=int, default=7, choices=range(4, 21), metavar='4–20')
    parser.add_argument('--warmups', type=int, default=4, choices=range(1, 32), metavar='1–31')
    args = parser.parse_args()
    tools = {name: shutil.which(name) for name in ('clang', 'node')}
    if not all(tools.values()):
        parser.error('clang and node must be on PATH')
    if platform.python_implementation() != 'CPython':
        parser.error('Run the pilot with CPython')
    env = os.environ.copy()
    for flag in ('NODE_OPTIONS', 'DYLD_INSERT_LIBRARIES', 'LD_PRELOAD'):
        env.pop(flag, None)

    with tempfile.TemporaryDirectory(prefix='language-pilot-') as work:
        directory = Path(work)
        binary = directory / 'worker-c'
        compile_args = [tools['clang'], *C_FLAGS, 'worker.c', 'kernels.c', '-o', str(binary)]
        command(compile_args, env)
        workers = {'C (Clang)': [str(binary)], 'JavaScript (Node.js)': [tools['node'], 'worker.mjs'],
                   'Python (CPython)': [sys.executable, '-I', 'worker.py']}
        checks = verify_workers(workers, directory, env)
        data = make_fixture()
        fixture = directory / 'transactions.tsv'
        fixture.write_bytes(data)
        cases = {'loop': (['loop', str(STEPS), str(SEED)], loop_oracle(STEPS, SEED)),
                 'report': (['report', str(fixture)], report_oracle(data))}
        for worker in workers.values():
            for inputs, expected in cases.values():
                worker_samples(worker, inputs, expected, 1, env, verify_only=True)
        if args.verify_only:
            print(f'Validated {checks} edge cases and both full pilot inputs on each of {len(workers)} workers.')
            print(f"Loop checksum {cases['loop'][1]}, fixture SHA-256 {hashlib.sha256(data).hexdigest()}")
            return

        versions = {
            'clang': command([tools['clang'], '--version'], env).splitlines()[:1],
            'node': json.loads(command([tools['node'], '-p', 'JSON.stringify({node:process.versions.node,v8:process.versions.v8})'], env)),
            'python': platform.python_version(),
        }
        if sys.platform == 'darwin':
            versions['macos_sdk'] = command(['xcrun', '--sdk', 'macosx', '--show-sdk-version'], env)
        metadata = host()
        started_at = datetime.now(timezone.utc).isoformat(timespec='seconds')
        before = condition()
        samples, summaries = measure(workers, cases, args.rounds, args.warmups, env)
        after = condition()

    sources = ('pilot.py', 'worker.c', 'kernels.c', 'kernels.h', 'worker.mjs', 'worker.py')
    result = {
        'series': 'AI Coding Classroom language benchmark pilot',
        'started_at_utc': started_at,
        'host': metadata, 'toolchains': versions,
        'conditions': {'before': before, 'after': after, 'application_threads': 1,
                       'cache': 'ordinary filesystem cache, following fixture creation and verification'},
        'commands': {'compile': ['clang', *C_FLAGS, 'worker.c', 'kernels.c', '-o', 'worker-c'],
                     'C (Clang)': ['./worker-c'], 'JavaScript (Node.js)': ['node', 'worker.mjs'],
                     'Python (CPython)': ['python3', '-I', 'worker.py']},
        'sources_sha256': {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in sources},
        'protocol': {'rounds': args.rounds, 'warmups_per_worker_process': args.warmups,
                     'shuffle_seed': SHUFFLE_SEED, 'edge_cases_per_worker': checks,
                     'fresh_process': 'launch, setup, work, output and exit',
                     'warmed_work': 'one measured in-process call after warm-ups in the same worker'},
        'loop': {'steps': STEPS, 'seed': SEED, 'checksum': cases['loop'][1]},
        'report': {'rows': ROWS, 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest(),
                   'category_counts_and_cents': cases['report'][1]},
        'samples': samples, 'summary': summaries,
    }
    report = json.dumps(result, indent=2) + '\n'
    if args.output:
        with args.output.open('x') as file:
            file.write(report)
        print(f'Wrote {len(samples)} measurements to {args.output}')
    else:
        print(report, end='')


if __name__ == '__main__':
    main()
