"""Linux matrix. Every candidate must pass both workloads before timing."""
import csv
import hashlib
import json
import os
from pathlib import Path
import random
import shlex
import shutil
import subprocess
import sys
from time import perf_counter_ns

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
import pilot

out = Path(os.environ['OUT']).resolve()
out.mkdir(exist_ok=True)
build = root / '.tools/build'
build.mkdir(parents=True, exist_ok=True)
os.chdir(build)
drivers = {}
manifest = {}
errors = {}


def run(argv, timeout=180):
    proc = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
    if proc.returncode:
        raise RuntimeError(f'{shlex.join(argv[:4])} returned {proc.returncode}: '
                           + (proc.stderr or proc.stdout)[:1400])
    return proc.stdout.strip()


def save(name, obj):
    (out / name).write_text(json.dumps(obj, indent=2)+'\n')


def register(label, command, version, *steps):
    print('Preparing', label, flush=True)
    try:
        for cmd in steps:
            run(shlex.split(cmd), timeout=300)
        tool = subprocess.run(shlex.split(version), text=True, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, timeout=30)
        if tool.returncode:
            raise RuntimeError(f'Could not measure version: {version} {tool.stdout[:150]}')
        argv = shlex.split(command)
        if not shutil.which(argv[0]):
            raise RuntimeError(f'Missing {argv[0]}')
        drivers[label] = argv
        manifest[label] = dict(build=steps, command=command, version=tool.stdout.strip()[:500])
    except Exception as exc:
        errors[label] = str(exc)
        print(label, str(exc), flush=True)


def prepare():
    run(['clang', '-O3', '-std=c17', '-Wall', '-Wextra', '-Werror', '-c', '../../worker.c','-o','c-driver.o'])
    run(['cc', '-shared', '-fPIC', '-O2', '../../matrix/clock.c', '-o', 'clock.so'])
    cpp = '../../matrix/kernels.cpp'
    register('C (Clang)', './c', 'clang --version', 'clang -std=c17 -O3 -Wall -Wextra -Werror ../../kernels.c c-driver.o -o c')
    register('C++ (Clang)', './cpp', 'clang --driver-mode=g++ --version', 'clang --driver-mode=g++ --gcc-toolchain=/usr --sysroot=/ -std=c++20 -O3 '
             '-isystem /usr/include/c++/13 -isystem /usr/include/x86_64-linux-gnu/c++/13 '
             f'-c {cpp} -o cpp.o', 'g++ cpp.o c-driver.o -o cpp')
    register('C (GCC)', './gcc-c', 'gcc --version', 'gcc -std=c17 -O3 ../../kernels.c c-driver.o -o gcc-c')
    register('C++ (GCC)', './gcc-cpp', 'g++ --version', f'g++ -std=c++20 -O3 {cpp} c-driver.o -o gcc-cpp')
    register('C++ (GCC -Ofast)', './gcc-fast', 'g++ --version', f'g++ -std=c++20 -Ofast {cpp} c-driver.o -o gcc-fast')
    register('C (Clang -O0)', './c-debug', 'clang --version', 'clang -std=c17 -O0 ../../kernels.c c-driver.o -o c-debug')
    register('Assembly (x86-64)', './asm', 'gcc --version', 'gcc ../../matrix/kernels.S c-driver.o -o asm')
    register('Fortran', './fort', 'gfortran --version',
             'gfortran -O3 -fwrapv ../../matrix/kernels.f90 c-driver.o -o fort')
    register('Rust', './rust', 'rustc --version',
             'rustc -O --crate-type staticlib ../../matrix/kernels.rs -o rust.a',
             'gcc c-driver.o rust.a -lpthread -ldl -lm -o rust')
    register('Zig', './zig-worker', 'zig version',
             'zig build-obj ../../matrix/kernels.zig -O ReleaseFast -fPIC -femit-bin=zig.o',
             'gcc c-driver.o zig.o -o zig-worker')
    register('Swift', './swift-worker', 'swiftc --version',
             'swiftc -O -parse-as-library ../../matrix/kernels.swift c-driver.o -o swift-worker')
    register('D', './d-worker', 'gdc --version',
             'gdc -O3 -frelease ../../matrix/kernels.d c-driver.o -o d-worker')
    register('Odin', './odin-worker', '../odin/odin version',
             '../odin/odin build ../../matrix/kernels.odin -file -no-entry-point -build-mode:obj -o:speed -out:odin.o',
             'gcc c-driver.o odin.o -lm -lpthread -o odin-worker')
    register('Nim', './nim-worker', 'nim --version',
             'nim c --hints:off -d:release --app:staticlib --noMain --out:nim.a ../../matrix/kernels.nim',
             'gcc c-driver.o nim.a -lm -ldl -o nim-worker')
    register('Free Pascal', './pascal', 'fpc -iV',
             'fpc -O3 -FE. -FU. -opascal.so ../../matrix/kernels.pas',
             'gcc c-driver.o ./pascal.so -Wl,-rpath,$ORIGIN -o pascal')
    register('Go', './go-worker', 'go version', 'go build -o go-worker ../../matrix/worker.go')
    register('Java', 'java -cp . Worker', 'java -version', 'javac -d . ../../matrix/Worker.java')
    register('Java (2 GiB)', 'java -Xms2g -Xmx2g -cp . Worker', 'java -version')
    register('Java (Epsilon, 2 GiB)', 'java -XX:+UnlockExperimentalVMOptions -XX:+UseEpsilonGC -Xms2g -Xmx2g -Xlog:disable -cp . Worker', 'java -version')
    register('Kotlin', 'java -jar kotlin.jar', 'kotlinc -version',
             'kotlinc ../../matrix/Worker.kt -include-runtime -d kotlin.jar')
    register('C# (.NET)', 'dotnet cs/Worker.dll', 'dotnet --info',
             'dotnet build ../../matrix/Worker.csproj -c Release --disable-build-servers -o cs')
    register('Dart (AOT)', './dart-worker', 'dart --version',
             'dart compile exe ../../matrix/worker.dart -o dart-worker')
    register('JavaScript (Node.js)', 'node ../../worker.mjs', 'node -v')
    bun='../node_modules/@oven/bun-linux-x64/bin/bun'
    deno='../node_modules/@deno/linux-x64-glibc/deno'
    register('JavaScript (Bun)', bun+' ../../worker.mjs', bun+' --version')
    register('JavaScript (Deno)', deno+' run --allow-read --no-config ../../worker.mjs', deno+' --version')
    register('Python (CPython)', 'python3 -I ../../worker.py', 'python3 -V')
    register('Python (PyPy)', 'pypy3 -I ../../worker.py', 'pypy3 -V')
    register('Lua 5.4', 'lua5.4 ../../matrix/worker.lua', 'lua5.4 -v')
    register('Lua 5.5', '../lua-5.5.1/src/lua ../../matrix/worker.lua', '../lua-5.5.1/src/lua -v',
             'make -C ../lua-5.5.1 -j2 linux')
    register('LuaJIT', 'luajit ../../matrix/worker.lua', 'luajit -v')
    register('Julia', 'julia --startup-file=no ../../matrix/worker.jl', 'julia --version')
    register('Common Lisp (SBCL)', 'sbcl --script ../../matrix/worker.lisp', 'sbcl --version')
    register('R', 'Rscript --vanilla ../../matrix/worker.R', 'Rscript --version')
    register('R (vectorized report)', 'env VECTOR_R=1 Rscript --vanilla ../../matrix/worker.R', 'Rscript --version')
    register('TypeScript (Bun)', bun+' ../../matrix/worker.ts', bun+' --version')
    register('Ruby', 'ruby ../../matrix/worker.rb', 'ruby --version')
    register('PHP', 'php ../../matrix/worker.php', 'php --version')
    register('Perl', 'perl ../../matrix/worker.pl', 'perl -v')
    register('OCaml', './ocaml-worker', 'ocamlopt -version',
             'cp ../../matrix/worker.ml ./worker.ml', 'ocamlopt -O3 unix.cmxa worker.ml -o ocaml-worker')
    register('Haskell', './hs-worker', 'ghc --version',
             'ghc -O2 -outputdir . ../../matrix/worker.hs -o hs-worker')
    register('Elixir', 'elixir --erl "+S 1:1" ../../matrix/worker.exs', 'elixir --version')
    register('Clojure', 'clojure ../../matrix/worker.clj', 'dpkg-query -W clojure')
    register('Scala', 'java -cp .:/usr/share/java/scala-library.jar ScalaWorker', 'scalac -version',
             'scalac -d . ../../matrix/Worker.scala')
    register('Scheme (Guile)', 'guile --no-auto-compile -s ../../matrix/worker.scm', 'guile --version')
    register('Forth', 'gforth ../../matrix/worker.fs', 'gforth --version')
    register('V', './v-worker', '../v/v version', '../v/v -prod -cc gcc -o v-worker ../../matrix/worker.v')
    register('Bash', 'bash ../../matrix/worker.sh', 'bash --version')
    register('COBOL', './cobol-worker', 'cobc -V',
             'cobc -free -x -O2 -o cobol-worker ../../matrix/worker.cob')
    register('Ada', './ada-worker', 'gnat --version',
             'gcc -O3 -c ../../matrix/ada_kernels.adb', 'gcc c-driver.o ada_kernels.o -lgnat -o ada-worker')
    register('Nelua', './nelua-worker', '../nelua/nelua --version', 'make -C ../nelua -j2',
             '../nelua/nelua -r -A -o nelua.a ../../matrix/kernels.nelua',
             'gcc c-driver.o nelua.a -lm -o nelua-worker')
    register('FreeBASIC', './fb-worker', '../freebasic/bin/fbc -version',
             'make -C ../freebasic -j4 bootstrap-minimal',
             '../freebasic/bin/fbc -O 3 -c ../../matrix/kernels.bas -o basic.o',
             'gcc c-driver.o basic.o -o fb-worker')
    register('Luau (module input)', '../luau/luau worker.luau -a', 'cat ../luau/version',
             'cp ../../matrix/worker.luau .')
    register('Python (Cython extension)', 'python3 -c "import worker; worker.main()"', 'env PYTHONPATH=../cython python3 -m cython --version',
             'env PYTHONPATH=../cython python3 ../../matrix/extension.py')
    for name in ('c','cpp','asm','fort','rust','zig-worker','gcc-c','gcc-cpp','gcc-fast','c-debug'):
        if Path(name).exists():
            (out / (name+'.asm')).write_text(run(['objdump','-d','--disassemble=loop_checksum',name]))


def checked(label, args, expected, count, timing=False):
    if label == 'Luau (module input)' and args[0]=='report':
        args=['report', Path(args[1]).stem]
    start = perf_counter_ns()
    stdout = run([*drivers[label], *args, str(count)])
    wall = perf_counter_ns()-start
    if stdout.startswith('['):
        durations = pilot.check_result(stdout, expected, count, verify_only=not timing)
    else:
        lines = stdout.splitlines()
        if len(lines) != count:
            raise ValueError('Unexpected sample count: '+stdout[:200])
        target = [expected] if isinstance(expected,int) else [v for pair in expected for v in pair]
        durations = []
        for line in lines:
            ns, *values = map(int, line.split())
            if ns < int(timing) or values != target:
                raise ValueError(f'Incorrect duration or result {line[:120]} for {args}')
            durations.append(ns)
    return wall,durations


def main():
    if sys.argv[1:] not in (['verify'], ['measure']):
        raise SystemExit('Use verify or measure')
    prepare()
    for variant,flags in (('default',[]),('fixed',['-Xms2g','-Xmx2g']),
                          ('epsilon',['-XX:+UnlockExperimentalVMOptions','-XX:+UseEpsilonGC','-Xms2g','-Xmx2g'])):
        probe = subprocess.run(['java',*flags,'-XX:+PrintCommandLineFlags','-version'],
                               stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        (out / ('java-'+variant+'.txt')).write_text(probe.stdout)

    data = pilot.make_fixture()
    Path('data.tsv').write_bytes(data)
    edge = b'63\t-000001\n01\t+000002\n63\t+000001\n00\t+999999\n01\t-999999\n'
    Path('edge.tsv').write_bytes(edge)
    Path('empty.tsv').write_bytes(b'')
    for f in Path('.').glob('*.tsv'):
        f.with_suffix('.luau').write_text('return ' + json.dumps(f.read_text()))
    cases = {'loop': (['loop', str(pilot.STEPS), str(pilot.SEED)],pilot.loop_oracle(pilot.STEPS, pilot.SEED)),
             'report': (['report','data.tsv'],pilot.report_oracle(data))}
    tests = [(['loop',str(n),str(seed)],pilot.loop_oracle(n,seed))
             for n,seed in [(0,7),(1,0),(1,4294967295),(17,0),(775,pilot.SEED),(1001,4294967295)]]
    tests += [(['report','empty.tsv'],pilot.report_oracle(b'')),
              (['report','edge.tsv'],pilot.report_oracle(edge)),*cases.values()]
    approved = []
    for label in drivers:
        try:
            for args,expected in tests:
                checked(label,args,expected,1)
            if label not in ('COBOL','Bash'):
                for args,expected in cases.values():
                    checked(label,args,expected,2,True)
            approved.append(label)
        except Exception as exc:
            errors[label] = str(exc)
        print(label, errors.get(label,'ok'),flush=True)
        save('verification.json',dict(approved=approved,errors=errors,tools=manifest))
    sources = [*root.glob('matrix/*'), *[root/f for f in ['kernels.c','kernels.h','worker.c','worker.mjs',
              'worker.py','pilot.py','pixi.lock','pixi.toml','run-linux.sh']]]
    save('inputs.json',dict(os_release=Path('/etc/os-release').read_text(), shuffle_seed=pilot.SHUFFLE_SEED, host=pilot.host(), conditions=pilot.condition(),cases=cases,
         fixture_sha256=hashlib.sha256(data).hexdigest(), sources={str(f.relative_to(root)):
         hashlib.sha256(f.read_bytes()).hexdigest() for f in sources if f.is_file()}))
    if sys.argv[1:] == ['verify']:
        return
    # Some workers use a different input path or clock. Keep them in separate panels.
    schedule=[(name,job,method) for name in approved for job in cases
              if not (job=='loop' and name=='R (vectorized report)')
              for method in ('fresh_process','warmed_work')
              if not (name in ('COBOL','Bash') and method=='warmed_work')
              if not (name=='Luau (module input)' and job=='report' and method=='fresh_process')]
    if not approved:
        raise RuntimeError('No workers verified')
    rnd=random.Random(pilot.SHUFFLE_SEED)
    samples={}
    with (out/'samples.jsonl').open('x') as f:
        for r in range(1,8):
            print('Round', r, flush=True)
            rnd.shuffle(schedule)
            for pos,(name,job,method) in enumerate(schedule,1):
                args,expected=cases[job]
                warmed=method=='warmed_work'
                wall,inner=checked(name,args,expected,5 if warmed else 1,warmed)
                ns=inner[-1] if warmed else wall
                samples.setdefault((name,job,method),[]).append(ns)
                print(json.dumps(dict(worker=name,workload=job,method=method,round=r,position=pos,
                                      ns=ns,wall_ns=wall,in_process_ns=inner[-1],warmup_ns=inner[:-1])),file=f,flush=True)
    save('after.json',pilot.condition())
    with (out/'summary.csv').open('x') as f:
        w=csv.writer(f)
        w.writerow(['worker','workload','method','n','median_ms','q1_ms','q3_ms','min_ms','max_ms'])
        for key,vals in sorted(samples.items()):
            s=pilot.summary(vals)
            w.writerow([*key,s['n'],*[s[i+'_ns']/1e6 for i in ['median','q1','q3','min','max']]])


if __name__=='__main__':
    main()
