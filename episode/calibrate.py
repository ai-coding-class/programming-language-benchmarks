"""Run only after matrix/launch.sh verify, inside the same disposable Linux session."""
import json
import os
from pathlib import Path
import resource
import shlex
import subprocess
import sys
import time

from protocol import FOCUS, SEED, STEPS, parse

ROOT = Path(__file__).resolve().parents[1]


def probe(command, n, timeout):
    # Use a fresh helper per child so ru_maxrss is specific to this worker on Linux.
    start = time.perf_counter_ns()
    proc = subprocess.run([*command, "loop", str(n), str(SEED), "1"], timeout=timeout,
                          check=True, text=True, capture_output=True)
    wall = time.perf_counter_ns() - start
    inner, = parse(proc.stdout, STEPS[n])
    return dict(steps=n, wall_ns=wall, in_process_ns=inner, checksum=STEPS[n],
                maxrss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)


def main():
    out = Path(os.environ["OUT"]).resolve()
    verified = json.loads((out/"verification.json").read_text())
    os.chdir(ROOT/'.tools/build')
    subprocess.run(['clang', '-std=c17', '-O3', '../../episode/loop_reference.c',
                    '-o', 'reference'], check=True)
    ref = subprocess.check_output(['./reference'], text=True)
    if dict(tuple(map(int, line.split())) for line in ref.splitlines()) != STEPS:
        raise ValueError("Independent loop reference mismatch")
    errors = {}
    with (out/"calibration.jsonl").open('x') as log:
        for label in FOCUS:
            try:
                if label not in verified["approved"]:
                    raise ValueError("Did not pass both pilot workloads")
                command = shlex.split(verified['tools'][label]['command'])
                timeout = 120
                for n in STEPS:
                    row = json.loads(subprocess.check_output([
                        sys.executable, '-B', __file__, str(n), str(timeout), *command], text=True))
                    row.update(worker=label, timeout_s=timeout)
                    print(json.dumps(row), file=log, flush=True)
                    print(label, n, row['checksum'], round(row['wall_ns']/1e9, 3), flush=True)
                    timeout = min(1500, max(120, int(row['wall_ns'] * 30 / 1e9)))
                    if row['maxrss_kib'] > 2 * 1024**2:
                        raise ValueError("Peak RSS above 2 GiB guard")
            except Exception as exc:
                errors[label] = str(exc)
                print(label, 'FAILED', exc, flush=True)
    (out/'calibration-errors.json').write_text(json.dumps(errors, indent=2))
    if errors:
        raise SystemExit("Incomplete calibration")


if __name__ == '__main__':
    if len(sys.argv) == 1:
        main()
    else:
        print(json.dumps(probe(sys.argv[3:], int(sys.argv[1]), int(sys.argv[2]))))
