#!/bin/bash
# Opus interim 2026-12-05: build_b.sh T FROM : eye stage + closed-eye blink cards (Jade r18 recipe) on top of FROM's fit (lidfit already in FROM).
# FROM must have build/FROM_xkeys.npz + FROM_expr_shots.json (gpu.sh .venv/bin/python tools/fit_xkeys.py FROM).
# Uses tools/eyepaint_b.py (closed cards sized like Jade r18 + transparent bbox triangle) and tools/apply_fit_b.py (closed cards also ride closure keys).
set -eu
cd "$(dirname "$0")"
T=$1; FROM=$2
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
B=~/opt/blender-4.5.17-linux-x64/blender
for ext in fit.npz tex.png etex.png vis.npz xkeys.npz expr_shots.json; do cp "build/${FROM}_$ext" "build/${T}_$ext"; done
[ -z "${PREFIT:-}" ] || bash -c "$PREFIT"
./gpu.sh .venv/bin/python tools/export_fit.py "$T" > "log/${T}_export.log" 2>&1
[ -z "${PREPAINT:-}" ] || bash -c "$PREPAINT"
CARDVIEWS=head_front,head_q34_l,head_q34_r EYEHOLE=mp ./gpu.sh .venv/bin/python tools/eyepaint_b.py "$T" fresh eyes=1,0 closedcards > "log/${T}_eye.log" 2>&1
./gpu.sh .venv/bin/python tools/sidecard.py "$T" > "log/${T}_side.log" 2>&1
[ -z "${POSTPAINT:-}" ] || bash -c "$POSTPAINT"
nice -n 10 "$B" -b build/wrap.blend --python-exit-code 2 -P tools/apply_fit_b.py -- "$T" > "log/${T}_apply.log" 2>&1
nice -n 10 "$B" -b "build/$T.blend" --python-exit-code 2 -P tools/add_xkeys.py -- "$T" > "log/${T}_xkeys.log" 2>&1
[ -z "${JAWSUB:-}" ] || nice -n 10 "$B" -b "build/$T.blend" --python-exit-code 2 -P tools/jawsub.py -- "$T" $JAWSUB > "log/${T}_jawsub.log" 2>&1
nice -n 10 "$B" -b "build/$T.blend" --python-exit-code 2 -P tools/export_base.py -- "$PWD/build/${T}_base.npz" > "log/${T}_npz.log" 2>&1
./eval.sh "$T" > "log/${T}_score.log" 2>&1
./eval.sh "$T" "build/${T}_expr_shots.json" > "log/${T}_expr_score.log" 2>&1
echo BUILD_B_DONE "$T"
