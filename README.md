# Programming language benchmarks

[![Verify workloads](https://github.com/ai-coding-class/programming-language-benchmarks/actions/workflows/verify.yml/badge.svg)](https://github.com/ai-coding-class/programming-language-benchmarks/actions/workflows/verify.yml)

Does the implementation that finishes an integer loop first also finish a transaction report first? This AI Coding Classroom pilot runs both jobs, checks every answer, and measures startup separately from warmed work.

| Implementation | Workloads |
| --- | --- |
| C with Clang | [Kernels](kernels.c) · [Timer and input](worker.c) |
| JavaScript on Node.js | [Worker](worker.mjs) |
| Python on CPython | [Worker](worker.py) |

**Pilot scope** — 1 million iterations and 100,000 records. See the [extended Linux pilot](MATRIX.md) for more languages, compiler settings and runtime comparisons. The [three-workload study](episode/README.md) adds one billion state updates and a prime sieve for 19 configurations. Its runner is separate from the pilot notebook.

## Try it on Kaggle

Download [the pilot notebook](https://github.com/ai-coding-class/programming-language-benchmarks/raw/refs/heads/main/kaggle-pilot.ipynb) and import it into a new Kaggle notebook. Choose a CPU session with Internet enabled and run all cells together. [Preview the notebook](kaggle-pilot.ipynb).

It fetches [the pinned runner](https://github.com/ai-coding-class/programming-language-benchmarks/tree/31ec97358917070779aa54646ed95a878946c1f3), verifies the workloads, then checks that all 84 measurements and 168 warm-up timings are present. Each experiment writes three files under a timestamped folder in the notebook output.

| File | Contents |
| --- | --- |
| `raw.json` | Timings in nanoseconds, inputs, output checks, host and tool versions |
| `summary.csv` | Median and quartiles in milliseconds for all 12 comparisons |
| `source.json` | Git revision and SHA-256 hashes for the lock file and raw data |

GitHub Actions runs the same cells to test the workflow on Linux. CI timings are for diagnostics only.

## Run locally

Use Linux or macOS with CPython 3.9+, Node.js 18+ and Clang with C17 support. No Python or npm packages are needed.

```sh
git clone https://github.com/ai-coding-class/programming-language-benchmarks.git
cd programming-language-benchmarks
./setup.sh
./verify.sh
./benchmark.sh
```

- `setup.sh` checks the tools on your path and prints their versions. It leaves your system unchanged.
- `verify.sh` runs the tests, builds in a temporary directory and checks eight edge cases and both full pilot inputs on every implementation.
- `benchmark.sh` verifies the workers before collecting samples. By default it writes a timestamped JSON file under `results/`. To choose a file, run `./benchmark.sh --output my-run.json`. Use a new filename for each run.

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
