#!/bin/bash
# Recover the approved mesh from bun a's local binary inputs and the fixed
# final placement. Re-solving the placement is documented in the report.
set -eu
cd "$(dirname "$0")"
source env.sh
mkdir -p tmp out build
cp ../3d/out/hair_streak.png out/base_streak.png
cp ../3d/build/pencil_{pink,blue}.glb build/
"$PY" sculpt.py out/cage_final.npz --angle 17 --forward .037 --width .075
"$PY" sweeps.py out/cage_final.npz out/hair_final.npz
"$PY" finish_pens.py out/hair_final.npz out/pens_3.json out/pens_final.json
"$PY" place_pencils.py out/pens_final.json
"$PY" ferrules.py out/pens_final.json
CAP=0 "$PY" build.py out/hair_final.npz out/pencils.npz "${1:-build/oj_core_j1c_bun3d_b.glb}"
