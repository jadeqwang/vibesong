#!/bin/bash
cd /home/jade/Documents/vibesong/work/jade_r15; export TMPDIR=$PWD/tmp; G='^W0|^I0|^INFO|^WARNING|^E0|^===|third_party|Warn|warn|hair surface'
KEEPXGAZE=1 tmp/merge/expr.sh b0 > log/expr_b0.log 2>&1
for r in eye eye2 nose mouth chin ear hairline; do .venv/bin/python tools/region.py b1 $r 2>&1 | grep -v -E "$G" | grep -E "^$r|Error|lpips" | cut -c1-200; done
for r in eye eye2 nose mouth chin; do .venv/bin/python tools/region.py b0 $r 2>&1 | grep -v -E "$G" | grep -E "^$r|Error|lpips" | cut -c1-200; done
for t in b1 b0; do .venv/bin/python tools/mouthzoom.py $t 2>&1 | grep -E "^MOUTH|Error" | cut -c1-200; done
.venv/bin/python metric/judge_pairs.py b1 2>&1 | grep -E "pairs|Error"
echo REGIONSDONE
