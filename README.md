# Programming language benchmarks

[![Verify workloads](https://github.com/ai-coding-class/programming-language-benchmarks/actions/workflows/verify.yml/badge.svg)](https://github.com/ai-coding-class/programming-language-benchmarks/actions/workflows/verify.yml)

**Does the fastest program for a million steps still lead when the job changes?** AI Coding Classroom tested four challenges in one shared Kaggle CPU session. Each program ran separately. The cars in the video replay the measured times.

[Reproduce the four races](episode/README.md#run-the-full-study-on-kaggle) · [Build the standings](episode/README.md#build-the-standings) · [Try three programs locally](#run-locally) · [Tested revision](https://github.com/ai-coding-class/programming-language-benchmarks/tree/d6a8fef63409dd634b30bbb6ae19e9f642c70aab)

## The programming language championship

| Race | What the program has to do | Entries on screen | Check |
| --- | --- | ---: | --- |
| 1. [Million-step sprint](#1-integer-loop) | Update one number a million times. Each step needs the previous result. | 39 | Checksum **3,201,154,045** |
| 2. [Sales report](#2-transaction-report) | Parse 100,000 sales and refunds. Count transactions and total the cents in each category. | 39 | All **64** counts and **64** totals |
| 3. [Prime numbers](episode/primes/) | Cross out multiples and find every prime through one million. | 19 | **78,498** primes, their sum and the largest prime |
| 4. [Billion-step finale](episode/loop_reference.c) | Run the first loop for 1,000 times as many steps without restarting. | 19 | Checksum **2,921,110,212** |

**Why 39 and then 19?** A car represents a particular program and toolchain. The first two races show 38 language setups plus one [handwritten x86-64 assembly entry](matrix/kernels.S). For that car, we wrote the processor instructions for the timed kernels directly. The last two use [19 setups chosen in advance](episode/protocol.py), including different ways to run JavaScript, Python and Lua. There was no qualifying cutoff. The [episode guide](episode/README.md#which-programs-race) explains how these groups fit into the larger experiment.

**How do we rank the cars?** Sort each program’s seven launch-to-exit times from shortest to longest. The fourth time is its median. We order the cars by that value, with the lowest time first. A small lead can disappear on the next run. Check the [spread and timing method](episode/README.md#read-the-results) before drawing conclusions.

## Pick a run

| Goal | Start here | What runs |
| --- | --- | --- |
| Reproduce the championship | [Full study on Kaggle](episode/README.md) | Four races, seven shuffled rounds, 1,834 measurements including extra comparisons |
| Check the basics on your machine | [Local pilot](#run-locally) or [small Kaggle notebook](#try-it-on-kaggle) | First two jobs in C (Clang), JavaScript (Node.js) and Python (CPython) |
| Compare compilers and runtimes on the two short jobs | [Extended Linux pilot](MATRIX.md) | 53 configurations with [task and timer exceptions](MATRIX.md#reading-the-output) |

The full study installs several gigabytes of tools inside a fresh disposable Kaggle session. For a quick check with tools already on your computer, use the local pilot.

## Run locally

Use Linux or macOS with CPython 3.9+, Node.js 18+ and Clang with C17 support. No Python or npm packages are needed.

```sh
git clone https://github.com/ai-coding-class/programming-language-benchmarks.git
cd programming-language-benchmarks
./verify.sh
./benchmark.sh
```

- `./verify.sh` calls [setup.sh](setup.sh) to check tool versions, builds in a temporary directory and verifies eight edge cases and both full pilot inputs on each implementation. Stop here for a correctness check.
- `./benchmark.sh` verifies the workers and writes a timestamped JSON file under `results/`. To choose a file, run `./benchmark.sh --output my-run.json` with a new filename.
- Inspect the pilot sources in [C](kernels.c) with its [driver](worker.c), [JavaScript](worker.mjs) and [Python](worker.py). The [episode checks](episode/README.md#check-locally) also cover prime numbers and the measurement schedule.

## Try it on Kaggle

For the three-program pilot, download [the pilot notebook](https://github.com/ai-coding-class/programming-language-benchmarks/raw/refs/heads/main/kaggle-pilot.ipynb) and import it into a new Kaggle notebook. Choose a CPU session with Internet enabled and run all cells together. [Preview the notebook](kaggle-pilot.ipynb).

It fetches [the pinned runner](https://github.com/ai-coding-class/programming-language-benchmarks/tree/31ec97358917070779aa54646ed95a878946c1f3), verifies the workloads, then checks that all 84 measurements and 168 warm-up timings are present. Each experiment writes three files under a timestamped folder in the notebook output.

| File | Contents |
| --- | --- |
| `raw.json` | Timings in nanoseconds, inputs, output checks, host and tool versions |
| `summary.csv` | Median and quartiles in milliseconds for all 12 comparisons |
| `source.json` | Git revision and SHA-256 hashes for the lock file and raw data |

GitHub Actions runs the same cells to test the workflow on Linux. CI timings are for diagnostics only.

## Check the work

### 1. Integer loop

Start at `0x12345678`. For each index from 0 through 999,999, rotate the previous state left by five bits, XOR it with the index and add `0x9e3779b9` modulo 2³². XOR all the resulting states together. The expected unsigned checksum is **3,201,154,045**. The next iteration depends on the previous result. The [reference implementation](pilot.py) uses division and remainder for rotation.

Inspect the optimized C kernel on your CPU with `clang -std=c17 -O3 -S kernels.c -o -`. Look for state updates inside a loop and a returned checksum. Matching outputs alone cannot prove which instructions ran.

### 2. Transaction report

Each implementation parses the same 1,100,000 bytes of synthetic data. Each ASCII row contains a two-digit category from 00 to 63, a tab, a sign, six digits in cents and a newline. For example, `07\t-000250\n` contributes one transaction and −250 cents to category 7.

The [fixture generator](pilot.py) derives each row from the SHA-256 of its four-byte big-endian row index. The fixture SHA-256 is `a6d332ca33f6c8f6f4a57b221fc4872626806d1d4016f5044459ba86e11f97e7`. The reference splits the rows and parses decimal integers. It checks all 64 pairs of counts and totals. The grand totals are **100,000 transactions** and **−4,196,408 cents**.

## Read a run

The [runner](pilot.py) starts one worker at a time. Each of seven rounds shuffles all 12 combinations of implementation, workload and timing method with a recorded random seed. Compilation and fixture generation happen before timing. Runtime helper threads may still run.

| JSON method | What the clock covers |
| --- | --- |
| `fresh_process` | Process launch through exit, including startup, input loading, work, output and capture. Files may be cached. |
| `warmed_work` | One function call after four warm-ups in the same process. File loading and output formatting fall outside this timer. |

Each warm-up and measured call must match the reference. The JSON contains raw samples, warm-ups, run order, versions, flags, source hashes and host details. Durations are in nanoseconds. Divide by 1,000,000 for milliseconds. Compare medians and the middle 50% within one workload, timing method and session. Treat close results with overlapping ranges as unresolved pending more runs. A fixed warm-up count may be insufficient for some runtimes.

## Attribution

The timings in [our original Short](https://www.youtube.com/watch?v=MrKOcXO3FJ0) came from [Benjamin Dicken’s published benchmark](https://benjdd.com/languages2/). See [his source and scripts](https://github.com/bddicken/languages). We wrote the workloads and runner in this repository for the follow-up. Each run produces new data for the machine and toolchains that ran it. The loop here uses a different algorithm, so its timings cannot be compared directly to the Short.

## Reproduce the Linux pilot

On x86-64 Linux with Git, curl, tar and sha256sum, run these commands from the repository root.

```sh
./run-linux.sh verify
./run-linux.sh benchmark
```

The first command downloads a checksum-verified Pixi release into `.tools/` and installs the [locked environment](pixi.lock) under `.pixi/`. The lock selects Clang 20.1.8, Node.js 22.23.5 and CPython 3.12.16. The second command reuses those tools for a full pilot and writes a JSON file under `results/`. Use an absolute path with `--output` to choose another location. These commands need network access on first use. They require no system package changes.

Run all workers for a comparison in a single session. Record the commit with `git rev-parse HEAD` and keep the raw JSON. A repeat on another machine or another hosted session is a separate experiment.
