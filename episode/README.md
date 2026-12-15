# Reproduce the four championship races

[Back to the project](../README.md) · [Run on Kaggle](#run-the-full-study-on-kaggle) · [Check the answers](#what-is-measured) · [Build the standings](#build-the-standings)

The championship uses three kinds of work across four races. We run the same loop at two distances, process a sales report and find prime numbers. The full session includes extra compilers and timing methods so you can investigate differences beyond the cars shown on screen.

**Recorded environment.** The shared Kaggle session reported an Intel Xeon at 2.20 GHz, four visible logical CPUs, a 30 GiB memory limit and Ubuntu 24.04.5 LTS on x86-64. C and C++ used Clang 20.1.8 with `-O3`. Other examples include Rust 1.75.0, Zig 0.13.0, CPython 3.12.16 and Node.js 22.23.5. Check your own session’s `inputs.json` and `verification.json` for differences.

## Check locally

From the repository root on macOS or Linux, use CPython 3.9+, Node.js 18+ and Clang with C17 support. These commands check the small pilot, the measurement protocol and the C, JavaScript and Python prime implementations. They install no toolchains and produce no rankings.

```sh
./verify.sh
python3 -B test_matrix.py
python3 -B episode/test_protocol.py
python3 -B episode/smoke.py
```

## Run the full study on Kaggle

Start a **fresh, disposable Ubuntu 24.04 x86-64 Kaggle CPU notebook** with Internet enabled. The [package installer](../matrix/packages.sh) runs as root and downloads several gigabytes inside that notebook. Keep it off your own computer. The [small pilot notebook](../kaggle-pilot.ipynb) runs a separate three-program test.

Paste this entire cell into the new notebook. It checks out the [exact code used for the races](https://github.com/ai-coding-class/programming-language-benchmarks/tree/d6a8fef63409dd634b30bbb6ae19e9f642c70aab). Leave `mode=measure` for the full study or change it to `mode=rehearse` for a shorter check. Use a new session for each attempt.

```bash
%%bash
set -euo pipefail
mode=measure
revision=d6a8fef63409dd634b30bbb6ae19e9f642c70aab
git clone -q https://github.com/ai-coding-class/programming-language-benchmarks.git /tmp/languages
cd /tmp/languages
git checkout --detach "$revision"
export OUT=/kaggle/working/study
mkdir "$OUT"
git rev-parse HEAD | tee "$OUT/revision.txt"
bash matrix/packages.sh > "$OUT/setup.log" 2>&1
bash episode/launch.sh "$mode"
```

Keep the session running through the final audit. Download the entire `study/` folder. A successful full run ends with `measure passed: 262 series, 1834 measurements.` If setup fails, inspect `setup.log`. If a worker fails, keep `failure.json` when present. Never combine partial sessions.

| Mode | What to expect |
| --- | --- |
| `measure` | Seven shuffled rounds, 133 billion-step commands, raw samples and a summary |
| `rehearse` | One round with 10 million steps in the long slot, 262 measurements and no standings |
| `calibrate` | Diagnostic loop scaling at four sizes for the 19 selected setups. These timings do not enter the standings. |

To repeat the [audit](audit.py) after download, run the following from the same source revision with the path to the downloaded folder. Substitute `rehearse` for a rehearsal.

```sh
python3 -B episode/audit.py /path/to/study measure
```

The auditor checks source hashes, the generated data, expected answers, worker list, timer choices and run order. It recomputes the summary from the raw samples. Even at the same revision, packages, preinstalled tools and shared CPU load can change between sessions. Save the installed versions with your results.

## Which programs race?

**Races 1 and 2** use the same 39 entries so a change of position compares the same field. We show one representative setup per language alongside handwritten assembly. For example, C and C++ both use Clang, JavaScript uses Node.js, Python uses CPython and Lua uses Lua 5.4. The [full registry](../matrix/run.py) includes additional compiler flags, runtimes and specialized implementations. The [standings example](#build-the-standings) lists the exact 39 labels.

**Races 3 and 4** use the same [19 invited configurations](protocol.py). We picked these before timing based on earlier results, viewer requests and runtime comparisons. Several represent the same language. The JavaScript programs use Node.js, Bun or Deno. Python runs on CPython and PyPy. Lua runs on Lua 5.4 and LuaJIT. We leave untested combinations unranked.

For the prime race, compare the 17 byte-based implementations together and the two Lua table implementations separately. Both Lua programs use the [same source](primes/sieve.lua). The storage choice can affect performance.

## What is measured?

| Work | Configurations | Per round |
| --- | ---: | --- |
| 1,000,000 dependent state updates | 52 | 52 command times, 50 fifth calls |
| 100,000 synthetic transactions, 64 categories | 53 | 52 command times, 51 fifth calls |
| Primes through 1,000,000 | 19 | 19 command times, 19 fifth calls |
| 1,000,000,000 dependent state updates | 19 | 19 command times |

That gives 262 comparisons per round, 1,834 samples across seven shuffled rounds, including 133 billion-step invocations. The counts cover the full experiment. For example, the first race shows 39 of the 52 timed commands. The 50 fifth-call measurements answer a separate question about repeated work. Check the [pilot exceptions](../MATRIX.md#reading-the-output) for R, Luau, Bash and COBOL. Find the exact build commands in the [loop and report registry](../matrix/run.py) and [prime registry](prime_workers.py).

### Loop checks

The [Short](https://www.youtube.com/watch?v=MrKOcXO3FJ0) used [Benjamin Dicken’s published results](https://benjdd.com/languages2/). His [legacy C program](https://github.com/bddicken/languages/blob/48fce55eef1aab3d88cbc969ae0824d6fca31fcc/loops/c/legacy/code.c) runs 10,000 groups of 100,000 remainder additions. Our [loop](../kernels.c) takes a runtime seed, rotates its previous 32-bit state, XORs the index, adds a constant modulo 2³² and folds each state into the checksum. The shared billion count does not make these programs interchangeable. Our [wide arithmetic reference](loop_reference.c) checks four sizes from 1 million to 1 billion. With seed `305419896`, the checksum must be **3,201,154,045** after one million steps and **2,921,110,212** after one billion. Inspect the generated code and scaling as well as the checksum.

### Sales report checks

Every program reads the same [sales file](../README.md#2-transaction-report) and parses each amount in cents. A refund adds one transaction and subtracts its amount from the total. We check all 128 outputs.

### Prime checks

The [prime challenge](primes/) marks multiples starting at each prime's square, then scans every integer from 2 through the limit. Through one million, the count is 78,498, the sum is 37,550,402,023 and the largest prime is 999,983. The [reference](oracles.py) uses trial division. Each worker checks 16 limits before measurement, including perfect squares and both ends of the range.

Each sieve starts with a fresh set of flags inside the timed work. Seven native kernels use the same C driver for allocation, deallocation and timing. Others use their runtime's equivalent byte storage, including a binary string in Ruby. Memory management and garbage collection may occur at different points across runtimes.

## Read the results

| File in `study/` | What to look for |
| --- | --- |
| `summary.csv` | One row per worker, workload and timer. Median, quartiles and observed range in milliseconds. Only produced by `measure`. |
| `samples.jsonl` | Every run, its round, position, worker output, timing in nanoseconds and host load. Divide nanoseconds by 1,000,000 for milliseconds. |
| `inputs.json`, `study.json` | Host, source hashes, fixture hash, answers, shuffle seed, prime commands and thread settings. |
| `verification.json`, `prime-checks.jsonl` | Tool versions, commands, worker checks and prime outputs for all 16 limits. |

The [runner](study.py) runs one command at a time and shuffles the order each round. The [launcher](launch.sh) sets OpenBLAS, OpenMP, Julia and Go concurrency limits to one. A runtime may still use helper threads. Compare only the same workload, clock and session.

- **Race clock** · `fresh_process` uses the wall time from launching the program through its exit, including startup, file loading, computation and output. The operating system may cache files. The billion-step test uses only this clock.
- **Inside that command** · `in_process_ns` is the time the worker reports for its own work. For example, [Rust](../matrix/kernels.rs) and [assembly](../matrix/kernels.S) share a [C driver](../worker.c) that loads the sales file before this timer starts. Comparing their inner times can show whether a gap persists after loading. It cannot identify a single cause.
- **Repeated call** · `warmed_work` times the fifth call in a separate process after four warm-ups with the input already loaded. A runtime may still be compiling code. This comparison is separate from the race standings.

**Why use the median?** Sort the seven times. Three are on either side of the fourth, so one exceptionally fast run cannot decide the race by itself. Use the unrounded median for the order. Look at all seven runs before claiming an advantage.

We call a lead clear only if the slower median is at least 1.05 times the faster median, the observed ranges are disjoint and the same entry leads in both rounds 1–3 and rounds 4–7 when comparing the two groups’ medians. Otherwise we treat the pair as unresolved. This rule does not assign a statistical confidence level. A different input, build or machine can change the order.

## Build the standings

After the audit passes, run this from the repository root. Replace `/path/to/study` with your downloaded folder. The example uses the same entries and timing method as the video. It prints the median and the full observed range in milliseconds, fastest first within each group. It sorts before rounding.

```sh
python3 -B - /path/to/study <<'PY'
import csv
import sys
from pathlib import Path
from episode.protocol import FOCUS, LUA

field = {
    "Ada", "Assembly (x86-64)", "Bash", "C (Clang)", "C# (.NET)", "C++ (Clang)",
    "COBOL", "Clojure", "Common Lisp (SBCL)", "D", "Dart (AOT)", "Elixir",
    "Forth", "Fortran", "Free Pascal", "FreeBASIC", "Go", "Haskell", "Java",
    "JavaScript (Node.js)", "Julia", "Kotlin", "Lua 5.4", "Nelua", "Nim",
    "OCaml", "Odin", "PHP", "Perl", "Python (CPython)", "R", "Ruby", "Rust",
    "Scala", "Scheme (Guile)", "Swift", "TypeScript (Bun)", "V", "Zig",
}
with (Path(sys.argv[1]) / "summary.csv").open(newline="") as f:
    rows = [r for r in csv.DictReader(f) if r["method"] == "fresh_process"]

def show(job, names, title):
    group = [r for r in rows if r["workload"] == job and r["worker"] in names]
    if (len(group) != len(names) or {r["worker"] for r in group} != set(names)
            or any(r["n"] != "7" for r in group)):
        raise ValueError(f"Incomplete results for {title}")
    print(f"\n{title} — median [min, max] in ms")
    group.sort(key=lambda r: float(r["median_ms"]))
    for rank, r in enumerate(group, 1):
        median, low, high = (float(r[k]) for k in ("median_ms", "min_ms", "max_ms"))
        print(f"{rank:2}  {r['worker']:<24} {median:10.3f}  [{low:.3f}, {high:.3f}]")

show("loop", field, "1. Sprint")
show("report", field, "2. Sales report")
show("primes", set(FOCUS) - set(LUA), "3. Primes — bytes")
show("primes", LUA, "3. Primes — Lua tables")
show("loop_1000000000", FOCUS, "4. Billion steps")
PY
```

## Optional generated-code checks

Run these commands in the same Kaggle notebook after the study. Each Bash cell starts with a fresh working directory and environment. The Free Pascal kernels live in shared libraries. Disassembling the launcher alone misses their bodies. Go may inline the loop into main.

```bash
%%bash
set -euo pipefail
cd /tmp/languages
export OUT=/kaggle/working/study
objdump -d .tools/build/pascal.so > "$OUT/pascal-library.asm"
objdump -d .tools/build/prime.so > "$OUT/prime-library.asm"
go tool objdump -s '^main[.](main|loop|sieve)$' .tools/build/go-worker > "$OUT/go.asm"
go tool objdump -s '^main[.](main|loop|sieve)$' .tools/build/p-go > "$OUT/p-go.asm"
```
