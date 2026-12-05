#!/bin/bash
set -eu
cd "$(dirname "$0")"
T=$1
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
B=~/opt/blender-4.5.17-linux-x64/blender
./gpu.sh .venv/bin/python tools/export_fit.py "$T" > "log/${T}_export.log" 2>&1
if [ "${2:-}" = eye ]; then
  CARDVIEWS=head_front,head_q34_l,head_q34_r EYEHOLE=mp ./gpu.sh .venv/bin/python tools/eyepaint.py "$T" fresh eyes=1,0 > "log/${T}_eye.log" 2>&1
  ./gpu.sh .venv/bin/python tools/sidecard.py "$T" > "log/${T}_side.log" 2>&1
fi
nice -n 10 "$B" -b build/wrap.blend --python-exit-code 2 -P tools/apply_fit.py -- "$T" > "log/${T}_apply.log" 2>&1
nice -n 10 "$B" -b "build/$T.blend" --python-exit-code 2 -P tools/export_base.py -- "$PWD/build/${T}_base.npz" > "log/${T}_npz.log" 2>&1
./eval.sh "$T" > "log/${T}_score.log" 2>&1
