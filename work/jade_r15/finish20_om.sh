#!/bin/bash
# finish.sh TAG : expressions (shape-key solve + Godot renders + scores_expr.json), blind-judge pairs, copy glb to the viewer
export TMPDIR=/home/jade/Documents/vibesong/work/jade_r15/tmp; mkdir -p $TMPDIR   # r20: /tmp tmpfs is full, scratch on disk
cd /home/jade/Documents/vibesong/work/jade_r15; T=$1; G='^W0|^I0|^INFO|^WARNING|^E0|^===|third_party|Warn|warn|hair surface'
flock /tmp/vibesong-gpu.lock .venv/bin/python tools/fit_expr.py $T 2>&1 | grep -v -E "$G"
.venv/bin/python metric/run15.py $T build/${T}_expr_shots.json 2>&1 | grep -v -E "$G"
.venv/bin/python metric/judge_pairs.py $T 2>&1 | grep -v -E "$G"
cp build/$T.glb ../../docs/pages/jade_char_local/media/3d/jade_r15.glb; cp build/$T.glb build/jade_r15.glb; cp build/$T.blend build/jade_r15.blend
