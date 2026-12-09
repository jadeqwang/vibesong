#!/bin/bash
set -eu
cd "$(dirname "$0")"; source env.sh
PY=/home/jade/Documents/vibesong/work/charlie_r1/.venv/bin/python
t=$1
$PY ac_run15.py "$t"
$PY ac_run15.py "$t" "build/${t}_expr_shots.json"
$PY ac_masked.py "$t"
$PY ac_cells.py "$t"
$PY ac_cells.py "${t}_m"
