#!/bin/sh
set -eu
root=$(dirname "$0")
if [ "$#" -eq 0 ]; then
    mkdir -p results
    set -- --output "results/pilot-$(date -u +%Y%m%dT%H%M%SZ).json"
fi
exec python3 -B "$root/pilot.py" "$@"
