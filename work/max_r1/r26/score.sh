#!/bin/bash
# r26/score.sh TAG.. (copy of r25 without the base re-score; base = metric/out/r25x1, same scored shot lists via symlinks): r26 tags on r26/r26s/godot, main + expr
cd /home/jade/Documents/vibesong/work/max_r1
for t in "$@"; do
GODOT_RENDER=$PWD/r26/r26s/godot/render.sh .venv/bin/python r21/run15_r21.py $t > r26/log/score_$t.log 2>&1
GODOT_RENDER=$PWD/r26/r26s/godot/render.sh .venv/bin/python r21/run15_r21.py $t build/${t}_expr_shots.json > r26/log/score_${t}_expr.log 2>&1
done
echo SCOREDONE
