#!/bin/bash
# Bun c: from bun b's final hair (out/hair_final.npz) -> wrapped base -> knot + nape -> pencils refit (x1.4 width) -> GLB.
# usage: build_c.sh TAG "knot params"  -> trial/TAG.npz, out/pens_TAG.json, build/oj_core_j1c_bun3d_TAG.glb
set -eu; cd "$(dirname "$0")"; source env.sh
TAG=$1; shift; KP="$*"
[ -f trial/base_wz0.0.npz ] || echo "missing trial/base_wz0.0.npz (knot.py out/hair_final.npz ... drop_old=1 wrap=0.028 wz=0.0, then strip region 4)"
"$PY" knot.py trial/base_wz0.0.npz trial/$TAG.npz $KP
systemd-run --user --scope --quiet -p MemoryMax=3G "$PY" fit_c.py trial/$TAG.npz out/pens_final.json out/pens_$TAG.json 1.4
"$PY" place_pencils.py out/pens_$TAG.json
"$PY" ferrules.py out/pens_$TAG.json
CAP=0 "$PY" build.py trial/$TAG.npz out/pencils.npz build/oj_core_j1c_bun3d_$TAG.glb
cp out/pencils.npz out/pencils_$TAG.npz; cp out/pencils_prev.npz out/pencils_prev_$TAG.npz
