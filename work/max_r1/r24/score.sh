#!/bin/bash
# r24/score.sh A B.. : score r24b (= r23x1 copy) on live godot and given r24 tags on r24/r24s/godot (combined aw9 runtime), main + expr
cd /home/jade/Documents/vibesong/work/max_r1
.venv/bin/python r21/run15_r21.py r24b > r24/log/score_b.log 2>&1
.venv/bin/python r21/run15_r21.py r24b build/r24b_expr_shots.json > r24/log/score_b_expr.log 2>&1
for t in "$@"; do
GODOT_RENDER=$PWD/r24/r24s/godot/render.sh .venv/bin/python r21/run15_r21.py $t > r24/log/score_$t.log 2>&1
GODOT_RENDER=$PWD/r24/r24s/godot/render.sh .venv/bin/python r21/run15_r21.py $t build/${t}_expr_shots.json > r24/log/score_${t}_expr.log 2>&1
done
echo SCOREDONE
