# Three CPU workloads

The original [53-configuration pilot](../MATRIX.md) remains available. This separate study adds a billion-step computation and a prime-number challenge for 19 configurations. All measured rows in a comparison must come from the same Linux CPU session.

## What is measured?

| Work | Configurations | Per round |
| --- | ---: | --- |
| 1,000,000 dependent state updates | 52 | 52 command times, 50 fifth calls |
| 100,000 synthetic transactions, 64 categories | 53 | 52 command times, 51 fifth calls |
| 1,000,000,000 dependent state updates | 19 | 19 command times |
| Primes through 1,000,000 | 19 | 19 command times, 19 fifth calls |

That gives 262 comparisons per round, 1,834 samples across seven shuffled rounds, including 133 billion-step invocations. A configuration may be a compiler, runtime or alternative implementation. Check the [pilot exceptions](../MATRIX.md#reading-the-output) for R, Luau, Bash and COBOL. The [roster](protocol.py) covers the historical leaders, viewer questions about compilers and missing languages, and runtime pairs worth retesting from the pilot. Other implementations remain visible at the original scale. The two loop sizes have separate charts.

The [Short](https://www.youtube.com/watch?v=MrKOcXO3FJ0) used [Benjamin Dicken’s published results](https://benjdd.com/languages2/). His legacy C program runs 10,000 groups of 100,000 remainder additions. Our [loop](../kernels.c) takes a runtime seed, rotates its previous 32-bit state, XORs the index, adds a constant modulo 2³² and folds each state into the checksum. The shared billion count does not make these programs interchangeable. Our [wide arithmetic reference](loop_reference.c) checks four sizes from 1 million to 1 billion. At seed 305419896 the final unsigned checksum must be 2921110212. Inspect the generated code and scaling as well as the checksum.

The [transaction report](../README.md#check-the-work) parses signed integer cents from the same local file. We check all 128 outputs. The [prime challenge](primes/) marks multiples starting at each prime's square, then scans every integer from 2 through the limit. Through one million, the count is 78,498, the sum is 37,550,402,023 and the largest prime is 999,983. The [reference](oracles.py) uses trial division. Each worker checks 16 limits before measurement, including perfect squares and both ends of the range.

Every sieve creates fresh zeroed flags inside the timed work. Seven native kernels use the same C driver for allocation, deallocation and timing. Others use their runtime's equivalent byte storage, including a binary string in Ruby. Lua 5.4 and LuaJIT use the identical Lua table implementation. Show these two separately since a table has a different storage cost. Memory management and garbage collection may occur at different points across runtimes.

## Check locally

Python 3.9+, Node.js 18+ and Clang suffice for these checks from the repository root. They do not install toolchains or produce a ranking.

```sh
python3 -B test_pilot.py
python3 -B test_matrix.py
python3 -B episode/test_protocol.py
python3 -B episode/smoke.py
```

## Run in a disposable Kaggle CPU session

Use a fresh Ubuntu 24.04 x86-64 CPU notebook with Internet enabled. The package step runs as root **inside the disposable notebook only**. It installs system packages and downloads several gigabytes. Keep it off your own computer. Start from a clean copy of the same source revision for each run. From its root, use the following Bash commands.

```bash
set -euo pipefail
export OUT=/kaggle/working/study
mkdir "$OUT"
bash matrix/packages.sh > "$OUT/setup.log" 2>&1
bash episode/launch.sh rehearse
```

Choose one mode per session.

- `calibrate` checks the four loop sizes for all 19 selected entries. The Linux helper records each command's wall time, internal time and child peak RSS in KiB. The first timeout is 120 seconds, then 30 times the previous command time, bounded to 120–1,500 seconds. Stop scaling a worker above 2 GiB RSS. These diagnostics never enter a chart.
- `rehearse` exercises the complete schedule once with 10 million steps in the long slot. It emits no ranking. Audit the downloaded folder with `python3 -B episode/audit.py /path/to/study rehearse`.
- `measure` runs all seven rounds with one billion steps in the long slot. It writes the raw output of every timed invocation and a summary. Use `python3 -B episode/audit.py /path/to/study measure` after download. Missing rows, changed answers, wrong clocks, missing workers or inconsistent summaries invalidate the session. Keep any failure log, fix the cause, then start clean.

The [launcher](launch.sh) builds and verifies all pilot entries first. It uses the same PATH and single-thread environment settings for the extra jobs. See [compilation commands](prime_workers.py), [timeouts and shuffle seed](protocol.py) and the recorded tools in verification.json. Source hashes, timing cases and thread settings are stored in inputs.json and study.json. The harness retains host load per invocation. Worker programs are single-threaded at application level. JITs and runtime helpers can use background threads. A shared CPU session cannot guarantee exclusive hardware.

## Read the results

A command time starts just before launching a new worker and includes startup, input, output and exit. The fifth-call clock is internal to a separate process with four prior calls, a loaded input and result printing outside each timer. The four warm-up durations are retained. Both clock types can include JIT activity. A fresh process does not imply a cold filesystem cache. Compare matching clocks and inputs. Keep one-billion-step comparisons on the command clock.

Report the median, inclusive quartiles and observed range for all seven rounds. For a clear lead require a slower-to-faster median ratio of at least 1.05, disjoint observed ranges and the same direction in rounds 1–3 and 4–7. Otherwise report the pair as unresolved. This presentation convention gives no confidence level. Shared-host noise, compiler flags, data layout and runtime behavior limit generalization. The three jobs do not identify a universal fastest language.

### Optional generated-code checks

Use the same build directory after completing a study. The Free Pascal kernels live in shared libraries. Disassembling the launcher alone misses their bodies. Go may inline the loop into main.

```bash
objdump -d .tools/build/pascal.so > "$OUT/pascal-library.asm"
objdump -d .tools/build/prime.so > "$OUT/prime-library.asm"
go tool objdump -s '^main[.](main|loop|sieve)$' .tools/build/go-worker > "$OUT/go.asm"
go tool objdump -s '^main[.](main|loop|sieve)$' .tools/build/p-go > "$OUT/p-go.asm"
```
