# Extended CPU pilot · 53 configurations

For the four championship races, including primes and one billion steps, use the [episode runner](episode/README.md#run-the-full-study-on-kaggle).

This pilot is a single-session comparison on Linux x86-64. It uses the [same inputs and reference results](README.md#check-the-work) as the small pilot. The goal is to find out which results change with the workload, startup, compiler or runtime. With all 53 configurations verified, the two jobs yield 205 comparisons per round and 1,435 measured samples over seven rounds. See the [exceptions](#reading-the-output) before comparing entries.

## Reproduce a session

Use a **new disposable Kaggle CPU session** with Internet enabled, Ubuntu 24.04 and an empty working directory. The package step installs system packages as root inside that session. It downloads several gigabytes. Keep it off your personal machine. For the smaller local pilot see the [main instructions](README.md#run-locally). Use this notebook cell once in a fresh session. This cell pins the [original extended pilot](https://github.com/ai-coding-class/programming-language-benchmarks/tree/b1886dda2480a780dcd04de44d7f932d4665a272).

```bash
%%bash
set -euo pipefail
revision=b1886dda2480a780dcd04de44d7f932d4665a272
git clone -q https://github.com/ai-coding-class/programming-language-benchmarks.git /tmp/languages
cd /tmp/languages
git checkout --detach "$revision"
export OUT=/kaggle/working/experiment
mkdir "$OUT"
git rev-parse HEAD | tee "$OUT/revision.txt"
bash matrix/packages.sh > "$OUT/setup.log" 2>&1
bash matrix/launch.sh measure
python3 -B matrix/audit.py "$OUT"
```

Use `verify` instead of `measure` and omit the final line for a correctness check only. Every measurement run already does verification. To audit a downloaded experiment, check out the same commit and run `python3 -B matrix/audit.py /path/to/experiment`. The auditor requires only Python. Run its unit tests with `python3 -B test_matrix.py`.

### Choosing what to compare

[The registry](matrix/run.py) contains the actual compile commands, flags and worker entry points. Most entries cover both jobs. The vectorized R entry is timed only for the sales report. Where the file is called `kernels.*`, the implementation provides the loop and parser and uses the same [C wrapper](worker.c) for clocks, CLI, file loading and output. The [handwritten assembly](matrix/kernels.S) targets Linux x86-64 System V. It is one implementation of the contract. The compiler output is also saved separately.

| Question | Configurations to inspect |
| --- | --- |
| Does the compiler matter? | C and C++ with Clang and GCC at -O3. Compare with C at -O0 or C++ at -Ofast separately. |
| What does an optimizer remove? | [An increment-only control](matrix/count.c) and the actual loop disassembly. The control never enters the timing table. |
| Do runtimes change the picture? | JavaScript on Node, Bun and Deno with identical source. TypeScript on Bun is separate. Python on CPython and PyPy. Lua 5.4 and 5.5, LuaJIT and standalone Luau. |
| What happens on a JVM? | Java and Kotlin, plus Scala and Clojure. Java defaults, a fixed 2 GiB heap, and Epsilon with that heap. See the actual flags in the three Java diagnostics files. |
| What about a different implementation strategy? | The R byte loop and a vectorized report with the same signed totals. CPython and a typed Cython extension compiled with GCC. Label these alternatives separately. |
| What else can run the same jobs? | Assembly, Fortran, Rust, Zig, Swift, D, Odin, Nim, Free Pascal, Go, C#, Dart, Julia, Common Lisp, Ruby, PHP, Perl, OCaml, Haskell, Elixir, Scheme, Forth, V, Bash, COBOL, Ada, Nelua and FreeBASIC. |

An entry in the registry is a candidate. Check `verification.json` for successful workers and exclusions before describing coverage. Free Pascal and FreeBASIC have their own labels. Neither is a substitute for another vendor’s compiler.

### Reading the output

- The [package list](matrix/ubuntu.tsv), [archive checksums](matrix/downloads.sha256), npm and Pixi locks constrain dependencies. Ubuntu package availability and preinstalled tools such as Julia and R may change. Keep the installed package report, version output and session information.
- `inputs.json` records the CPU, OS kernel, available resources, initial conditions, shuffle seed, source hashes, fixture hash and full expected results. `verification.json` records build and run commands, versions and errors. All six loop edge cases, both report edge cases and both full inputs must match before admission. Every measured result and warm-up is checked again at runtime. Output equality on this fixture does not prove identical behavior on arbitrary malformed input.
- `samples.jsonl` records nanoseconds, order and timing boundaries. A **fresh process** starts before launch and ends after output capture. It includes startup, file reads, work and printing. A **warmed call** times the fifth call inside a new process after four warm-ups with the input in memory. Compilation of executables and fixture creation happen earlier. JIT work, allocation and helper threads can still affect measurements. File caches are left in place.
- Bash and COBOL have fresh measurements only. Luau receives the same report bytes through a generated module and has no fresh report comparison. R’s vectorized entry contributes only report measurements. Inspect clock resolution before comparing short calls. For example, R and SBCL can report coarse elapsed times. Compare fresh measurements when worker clocks differ.
- `summary.csv` gives milliseconds for seven shuffled rounds with inclusive quartiles. `after.json` records conditions at the end. The auditor recomputes the fixture, source hashes, schedule, clock choice, counts and summary statistics. Raw rows contain durations. The program checks the actual answers before writing those rows.
- Compare only the same workload and boundary within a session. Group overlapping middle ranges or inconsistent order as unresolved. Inspect all seven points and warm-up traces before interpreting any gap. A shared VM has variable load, and four warm-ups may be insufficient. This pilot does not establish a universal ranking or predict a complete application.
