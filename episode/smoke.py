"""Short portable smoke test. Compiles in a temporary directory, records no timings."""
from pathlib import Path
import subprocess
import sys
import tempfile

from oracles import trial_division
from protocol import parse

HERE = Path(__file__).resolve().parent
SOURCE = HERE / 'primes'


def check(commands):
    cases = trial_division()
    for name, command in commands.items():
        for n, answer in cases.items():
            calls = 5 if n == 1000000 else 1
            stdout = subprocess.check_output([*command, str(n), str(calls)], text=True, timeout=60)
            parse(stdout, answer, calls, verify_only=n < 1000000)
        print(name, len(cases), 'limits checked', flush=True)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as work:
        binary = Path(work) / 'sieve'
        subprocess.run(['clang', '-std=c17', '-O3', '-Wall', '-Wextra', '-Werror',
                        SOURCE/'driver.c', SOURCE/'sieve.c', '-o', binary], check=True)
        check({'C': [binary], 'Node.js': ['node', SOURCE/'sieve.mjs'],
               'Python': [sys.executable, '-I', SOURCE/'sieve.py']})
