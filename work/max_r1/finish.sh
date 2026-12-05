#!/bin/bash
# finish.sh TAG : expressions (shape-key solve + Godot renders + scores_expr.json), blind-judge pairs, copy glb to the viewer
cd /home/jade/Documents/vibesong/work/max_r1; T=$1; G='^W0|^I0|^INFO|^WARNING|^E0|^===|third_party|Warn|warn|hair surface'
flock /tmp/vibesong-gpu.lock .venv/bin/python tools/fit_expr.py $T 2>&1 | grep -v -E "$G"
.venv/bin/python metric/run15.py $T build/${T}_expr_shots.json 2>&1 | grep -v -E "$G"
.venv/bin/python metric/judge_pairs.py $T 2>&1 | grep -v -E "$G"
cp build/$T.glb ../../docs/pages/jade_char_local/media/3d/max_r1.glb; cp build/$T.glb build/max_r1.glb; cp build/$T.blend build/max_r1.blend
