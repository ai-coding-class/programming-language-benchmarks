#!/bin/sh
# Use the caller's environment without modifying global toolchains.
set -eu
for tool in python3 node clang; do
    command -v "$tool" >/dev/null || { echo "Missing $tool on PATH" >&2; exit 1; }
done
python3 -c 'import platform, sys
if platform.python_implementation() != "CPython" or sys.version_info < (3, 9):
    sys.exit("Use CPython 3.9 or newer")
print("CPython", platform.python_version())'
node -e 'if (+process.versions.node.split(".")[0] < 18) throw Error("Use Node.js 18 or newer")
console.log("Node.js", process.version, "V8", process.versions.v8)'
clang --version | head -n 1
