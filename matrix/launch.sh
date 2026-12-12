#!/bin/bash
set -euo pipefail
: "${OUT:?provide a new output directory}"
export DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1 DOTNET_CLI_DO_NOT_USE_MSBUILD_SERVER=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 JULIA_NUM_THREADS=1 GOMAXPROCS=1
export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
export PATH="$PWD/.tools/kotlinc/bin:$PWD/.tools/dart-sdk/bin:$PWD/.tools/zig-linux-x86_64-0.13.0:$PWD/.tools/swift-6.2-RELEASE-ubuntu24.04/usr/bin:$JAVA_HOME/bin:$PATH"
bash run-linux.sh verify
export PATH="$PWD/.pixi/envs/default/bin:$PATH"
python3 -B matrix/run.py "$@"
clang -O3 -S matrix/count.c -o "$OUT/count.s"
