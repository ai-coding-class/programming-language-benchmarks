#!/bin/sh
set -eu
cd "$(dirname "$0")"
./setup.sh
python3 -B test_pilot.py
exec python3 -B pilot.py --verify-only
