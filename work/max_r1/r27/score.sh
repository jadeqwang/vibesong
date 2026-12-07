#!/bin/bash
# r27/score.sh TAG.. (copy of r26/score.sh; base = metric/out/r26x1): r27 tags on r27/r27s/godot, main + expr
cd /home/jade/Documents/vibesong/work/max_r1
for t in "$@"; do
GODOT_RENDER=$PWD/r27/r27s/godot/render.sh .venv/bin/python r21/run15_r21.py $t > r27/log/score_$t.log 2>&1
GODOT_RENDER=$PWD/r27/r27s/godot/render.sh .venv/bin/python r21/run15_r21.py $t build/${t}_expr_shots.json > r27/log/score_${t}_expr.log 2>&1
done
echo SCOREDONE
