#!/bin/bash
set -eu
cd "$(dirname "$0")"
T=$1
SRC=$2
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
B=~/opt/blender-4.5.17-linux-x64/blender
cp "build/${SRC}_look.json" "build/${T}_look.json"
cp "build/${SRC}_fit.npz" "build/${T}_fit.npz"
nice -n 10 .venv/bin/python tools/shot_set.py "$SRC" "$T"
nice -n 10 "$B" -b "build/$SRC.blend" --python-exit-code 2 -P tools/assemble.py -- "$T" > "log/${T}_assemble.log" 2>&1
.venv/bin/python tools/hat_clip.py "build/${T}_raw.glb" "build/$T.glb"
nice -n 10 "$B" -b "build/$T.blend" --python-exit-code 2 -P tools/export_base.py -- "$PWD/build/${T}_base.npz" > "log/${T}_npz.log" 2>&1
./eval.sh "$T" > "log/${T}_score.log" 2>&1
./eval.sh "$T" "build/${T}_expr_shots.json" > "log/${T}_expr.log" 2>&1
godot/render.sh "build/$T.glb" "build/${T}_extra_shots.json" "metric/out/$T" "build/${T}_look.json" > "log/${T}_extra.log" 2>&1
