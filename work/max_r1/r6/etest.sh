#!/bin/bash
# r6/etest.sh SRC TAG opts... : eyetail + neutral/expr scores + orbit sheet
cd /home/jade/Documents/vibesong/work/max_r1; S=$1; T=$2; shift 2; export TMPDIR=$PWD/tmp
G='^W0|^I0|^INFO|^WARNING|^E0|^===|third_party|Warn|warn|hair surface'
nice .venv/bin/python r6/tools/eyetail.py $S $T "$@" 2>&1 | grep -E "EYETAIL|E6|pivot|Error|line [0-9]"
nice -n 10 .venv/bin/python metric/run15_r6m.py $T 2>&1 | grep -v -E "$G" | grep "^head" | cut -c1-200
nice -n 10 .venv/bin/python metric/run15_r6m.py $T build/${T}_expr_shots.json 2>&1 | grep -v -E "$G" | grep "^head" | cut -c1-200
nice .venv/bin/python r6/orb.py $T 2>&1 | grep ORB
