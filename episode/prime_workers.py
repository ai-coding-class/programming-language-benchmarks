"""Build in the matrix build directory, using the same toolchain as each loop."""
from pathlib import Path
import shlex
import subprocess

P = '../../episode/primes'
DRIVER = f'clang -O3 -std=c17 -Wall -Wextra -Werror -c {P}/driver.c -o prime-driver.o'
NATIVE = {
    'C (Clang)': ('./p-c', f'clang -O3 -std=c17 {P}/sieve.c prime-driver.o -o p-c'),
    'C++ (Clang)': ('./p-cpp', f'clang --driver-mode=g++ --gcc-toolchain=/usr --sysroot=/ -O3 '
                    f'-std=c++20 -c {P}/sieve.cpp -o p-cpp.o', 'g++ p-cpp.o prime-driver.o -o p-cpp'),
    'Assembly (x86-64)': ('./p-asm', f'gcc {P}/sieve.S prime-driver.o -o p-asm'),
    'Free Pascal': ('./p-pas', f'fpc -O3 -FE. -FU. -oprime.so {P}/sieve.pas',
                    'gcc prime-driver.o ./prime.so -Wl,-rpath,$ORIGIN -o p-pas'),
    'Fortran': ('./p-fort', f'gfortran -O3 -fwrapv {P}/sieve.f90 prime-driver.o -o p-fort'),
    'Rust': ('./p-rust', f'rustc -O --crate-type staticlib {P}/sieve.rs -o p-rust.a',
             'gcc prime-driver.o p-rust.a -lpthread -ldl -lm -o p-rust'),
    'Zig': ('./p-zig', f'zig build-obj {P}/sieve.zig -O ReleaseFast -fPIC -femit-bin=p-zig.o',
            'gcc prime-driver.o p-zig.o -o p-zig'),
}
WORKERS = {
    **NATIVE,
    'Go': ('./p-go', f'go build -o p-go {P}/sieve.go'),
    'Java': ('java -cp . Sieve', f'javac -d . {P}/Sieve.java'),
    'Kotlin': ('java -jar p-kotlin.jar', f'kotlinc {P}/Sieve.kt -include-runtime -d p-kotlin.jar'),
    'C# (.NET)': ('dotnet p-cs/Sieve.dll',
                  f'dotnet build {P}/Sieve.csproj -c Release --disable-build-servers -o p-cs'),
    'JavaScript (Node.js)': (f'node {P}/sieve.mjs',),
    'JavaScript (Bun)': (f'../node_modules/@oven/bun-linux-x64/bin/bun {P}/sieve.mjs',),
    'JavaScript (Deno)': (f'../node_modules/@deno/linux-x64-glibc/deno run --allow-read --no-config {P}/sieve.mjs',),
    'Python (CPython)': (f'python3 -I {P}/sieve.py',),
    'Python (PyPy)': (f'pypy3 -I {P}/sieve.py',),
    'Ruby': (f'ruby {P}/sieve.rb',),
    'Lua 5.4': (f'lua5.4 {P}/sieve.lua',),
    'LuaJIT': (f'luajit {P}/sieve.lua',),
}


def build(out):
    subprocess.run(shlex.split(DRIVER), timeout=60, check=True)
    for name, (command, *steps) in WORKERS.items():
        for step in steps:
            subprocess.run(shlex.split(step), timeout=300, check=True)
        if name in NATIVE:
            with (out/(command[2:] + '.asm')).open('w') as dest:
                subprocess.run(['objdump','-d','--disassemble=sieve',command],
                               check=True, stdout=dest)
