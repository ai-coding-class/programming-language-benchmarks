#!/bin/bash
set -euo pipefail
mode=${1:-}
case "$mode" in
  calibrate|rehearse|measure) ;;
  *) echo "Usage: bash episode/launch.sh calibrate|rehearse|measure" >&2; exit 2 ;;
esac
test ! -e "$OUT/inputs.json"
# Source for the exact PATH and thread limits used to build and verify all workers.
set -- verify
source matrix/launch.sh
if [[ $mode == calibrate ]]; then
  python3 -B episode/calibrate.py
else
  python3 -B episode/study.py "$mode"
  python3 -B episode/audit.py "$OUT" "$mode"
fi
