#!/bin/bash
set -eu
cd "$(dirname "$0")"
T=$1
FROM=$2
ACTION=$3
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
B=~/opt/blender-4.5.17-linux-x64/blender
for ext in fit.npz tex.png etex.png vis.npz; do cp "build/${FROM}_$ext" "build/${T}_$ext"; done
if [ "$ACTION" = eye ]; then
 ./gpu.sh .venv/bin/python tools/lidfit.py "$T" iters=2 > "log/${T}_lid.log" 2>&1
 ./build_fit.sh "$T" eye
else
 for ext in apply.npz look.json shots.json tex_final.png etex_final.png lash.npz lash.png; do
    [ ! -e "build/${FROM}_$ext" ] || cp "build/${FROM}_$ext" "build/${T}_$ext"
 done
 ./gpu.sh .venv/bin/python tools/feature_paint.py "$T" "$ACTION" > "log/${T}_paint.log" 2>&1
 nice -n 10 "$B" -b build/wrap.blend --python-exit-code 2 -P tools/apply_fit.py -- "$T" > "log/${T}_apply.log" 2>&1
 cp "build/${FROM}_base.npz" "build/${T}_base.npz"
 ./eval.sh "$T"
fi
