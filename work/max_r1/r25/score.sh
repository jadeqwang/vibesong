#!/bin/bash
# r25/score.sh A B.. (copy of r24): score r25b (= r24x1 copy) on live godot and given r25 tags on r25/r25s/godot (combined aw10 runtime), main + expr
cd /home/jade/Documents/vibesong/work/max_r1
.venv/bin/python r21/run15_r21.py r25b > r25/log/score_b.log 2>&1
.venv/bin/python r21/run15_r21.py r25b build/r25b_expr_shots.json > r25/log/score_b_expr.log 2>&1
for t in "$@"; do
GODOT_RENDER=$PWD/r25/r25s/godot/render.sh .venv/bin/python r21/run15_r21.py $t > r25/log/score_$t.log 2>&1
GODOT_RENDER=$PWD/r25/r25s/godot/render.sh .venv/bin/python r21/run15_r21.py $t build/${t}_expr_shots.json > r25/log/score_${t}_expr.log 2>&1
done
echo SCOREDONE
