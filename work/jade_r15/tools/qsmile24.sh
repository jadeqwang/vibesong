#!/bin/bash
# qsmile.sh TAG : r23 eyes: solve + render + score the 3/4 smile shot (tools/q34smile24.py); results kept apart from the four front expression shots
# (metric/out/TAG/scores_q34smile.json, head_q34_smile.png); run BEFORE merge20/expr.sh (both write metric/out/TAG/scores_expr.json; expr.sh must be the last writer).
cd /home/jade/Documents/vibesong/work/jade_r15; export TMPDIR=$PWD/tmp; T=$1; G='^W0|^I0|^INFO|^WARNING|^E0|^===|third_party|Warn|warn|hair surface'
E21_PIV=$PWD/build/${T}_eyepiv.npz E21_TUCK=1 E21_FILL=1 flock /tmp/vibesong-gpu.lock .venv/bin/python tools/q34smile24.py $T 2>&1 | grep -E "^Q34SMILE24|Error|line [0-9]" | cut -c1-300
.venv/bin/python metric/run15.py $T build/${T}_q34smile_shots.json 2>&1 | grep -v -E "$G" | cut -c1-260
cp metric/out/$T/scores_expr.json metric/out/$T/scores_q34smile.json
