#!/bin/bash
# r22/score.sh : score r22base (= r21x1 symlinks) on live godot and r22a on its patched copy r22/r22a/godot, main + expr, identical shot lists
cd /home/jade/Documents/vibesong/work/max_r1
.venv/bin/python r21/run15_r21.py r22base > r22/log/score_base.log 2>&1
.venv/bin/python r21/run15_r21.py r22base build/r22base_expr_shots.json > r22/log/score_base_expr.log 2>&1
GODOT_RENDER=$PWD/r22/r22a/godot/render.sh .venv/bin/python r21/run15_r21.py r22a > r22/log/score_a.log 2>&1
GODOT_RENDER=$PWD/r22/r22a/godot/render.sh .venv/bin/python r21/run15_r21.py r22a build/r22a_expr_shots.json > r22/log/score_a_expr.log 2>&1
echo SCOREDONE
