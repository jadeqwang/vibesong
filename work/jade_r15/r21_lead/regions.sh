#!/bin/bash
# regions.sh CAND BASE : region zooms + mouth zoom + judge pairs
cd /home/jade/Documents/vibesong/work/jade_r15; export TMPDIR=$PWD/tmp; G='^W0|^I0|^INFO|^WARNING|^E0|^===|third_party|Warn|warn|hair surface'
for t in $1 $2; do export E21_PIV=$PWD/build/${t}_eyepiv.npz
for r in eye eye2 nose mouth chin ear hairline; do .venv/bin/python tools/region.py $t $r 2>&1 | grep -v -E "$G" | grep -E "^$r|Error|lpips" | cut -c1-200; done
REGZOOM=8 .venv/bin/python tools/region.py $t mouth 2>&1 | grep -E "^mouth|Error|lpips" | cut -c1-200
.venv/bin/python tools/mouthzoom.py $t 2>&1 | grep -E "^MOUTH|Error" | cut -c1-200; done
.venv/bin/python metric/judge_pairs.py $1 2>&1 | grep -E "pairs|Error"
echo REGIONSDONE
