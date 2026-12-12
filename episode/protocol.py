"""Frozen inputs, timing boundaries and comparison groups for the episode."""
import json
import random
from pathlib import Path
from hashlib import sha256

# The first three in the Short, disputed claims, runtime pairs and the two pilot reversals.
FOCUS = (
    "Zig", "Rust", "C (Clang)", "C++ (Clang)", "Assembly (x86-64)", "Fortran",
    "Go", "Java", "Kotlin", "C# (.NET)", "Free Pascal",
    "JavaScript (Node.js)", "JavaScript (Bun)", "JavaScript (Deno)",
    "Python (CPython)", "Python (PyPy)", "Lua 5.4", "LuaJIT", "Ruby",
)

STEPS = {1_000_000: 3201154045, 10_000_000: 4214997452,
         100_000_000: 2823150394, 1_000_000_000: 2921110212}
SEED = 305419896


def parse(stdout, expected, calls=1, *, verify_only=False):
    """The C driver and JS/Python emit JSON, other runtimes use decimal columns."""
    lines = stdout.strip().splitlines()
    if len(lines) != calls:
        raise ValueError(f"Expected {calls} answers, received {len(lines)}")
    samples = []
    for line in lines:
        if line.startswith('['):
            ns, actual = json.loads(line)
        else:
            ns, *values = map(int, line.split())
            if isinstance(expected, list) and expected and isinstance(expected[0], list):
                actual = [values[i:i+2] for i in range(0, len(values), 2)]
            else:
                actual = values[0] if len(values) == 1 else values
        if type(ns) is not int or ns < (0 if verify_only else 1) or json.dumps(actual) != json.dumps(expected):
            raise ValueError(f"Bad timing or answer {line[:140]}, expected {expected}")
        samples.append(ns)
    return samples

SHUFFLE_SEED = 20261212
ROUNDS = {'rehearse': 1, 'measure': 7}
LONG = {'rehearse': 10_000_000, 'measure': 1_000_000_000}
LUA = ('Lua 5.4', 'LuaJIT')
ROOT = Path(__file__).resolve().parents[1]


def sources():
    files = [*(ROOT/'episode').glob('*.py'), *(ROOT/'episode').glob('*.sh'),
             ROOT/'episode/loop_reference.c', *(ROOT/'episode/primes').glob('*')]
    return {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest()
            for p in sorted(files) if p.is_file() and not p.name.startswith('.')}


def cases(mode, report):
    long = LONG[mode]
    return {
        'loop': [['loop', '1000000', str(SEED)], STEPS[1_000_000]],
        'report': [['report', 'data.tsv'], report],
        'loop_' + str(long): [['loop', str(long), str(SEED)], STEPS[long]],
        'primes': [['1000000'], [78498, 37550402023, 999983]],
    }


def schedule(approved, mode):
    jobs = []
    for label in approved:
        for workload in ('loop', 'report'):
            if workload == 'loop' and label == 'R (vectorized report)':
                continue
            if workload != 'report' or label != 'Luau (module input)':
                jobs.append((label, workload, 'fresh_process'))
            if label not in ('Bash', 'COBOL'):
                jobs.append((label, workload, 'warmed_work'))
    for label in FOCUS:
        jobs.append((label, 'loop_' + str(LONG[mode]), 'fresh_process'))
        jobs.append((label, 'primes', 'fresh_process'))
        jobs.append((label, 'primes', 'warmed_work'))
    rng = random.Random(SHUFFLE_SEED)
    for r in range(1, ROUNDS[mode] + 1):
        rng.shuffle(jobs)
        for pos, key in enumerate(jobs, 1):
            yield r, pos, key


def timeout_for(label, job):
    if job == 'loop_1000000000':
        return {'Python (CPython)': 1200, 'Ruby': 900, 'Lua 5.4': 240}.get(label, 180)
    return 180
