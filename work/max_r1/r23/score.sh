#!/bin/bash
# r23/score.sh A B.. : score r23b (= r22x1 copy) on live godot and given r23 tags on r23/r23s/godot (combined aw8 runtime), main + expr
cd /home/jade/Documents/vibesong/work/max_r1
.venv/bin/python r21/run15_r21.py r23b > r23/log/score_b.log 2>&1
.venv/bin/python r21/run15_r21.py r23b build/r23b_expr_shots.json > r23/log/score_b_expr.log 2>&1
for t in "$@"; do
GODOT_RENDER=$PWD/r23/r23s/godot/render.sh .venv/bin/python r21/run15_r21.py $t > r23/log/score_$t.log 2>&1
GODOT_RENDER=$PWD/r23/r23s/godot/render.sh .venv/bin/python r21/run15_r21.py $t build/${t}_expr_shots.json > r23/log/score_${t}_expr.log 2>&1
done
echo SCOREDONE
