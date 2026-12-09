#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source env.sh
if [[ -d "$TMPDIR/accelerator/embreex" ]]; then
  export PYTHONPATH="$TMPDIR/accelerator:$PYTHONPATH" TBB_NUM_THREADS=2
fi
i=../3d_opus_i
mkdir -p build out tmp/j7_scratch
cp "$i"/build/pencil_{pink,blue}.glb build/
"$PY" sculpt_j.py
if [[ ${REFIT:-0} == 1 ]]; then
  OCC=1 NTRY=20000 systemd-run --user --scope --quiet -p MemoryMax=2700M "$PY" fit_j.py out/hair_j.npz "$i/out/pens_i.json" out/pens_j.json 1.4
fi
"$PY" "$i/place_pencils.py" out/pens_j.json
"$PY" "$i/ferrules.py" out/pens_j.json
release=build
if [[ ${REBUILD_CHECK:-0} == 1 ]]; then release=tmp/rebuild_check; fi
mkdir -p "$release"
bare="$release/oj_core_j1c_bun3d_j.glb"
"$PY" build_j.py out/hair_j.npz out/pencils.npz "$bare"
j7=$(realpath ../../jade_r15/tmp/astra_j7)
bwrap --ro-bind / / --dev /dev --proc /proc --bind "$PWD" "$PWD" \
  --bind "$PWD/tmp/j7_scratch" "$j7/tmp" --chdir "$PWD" \
  "$j7/combine.sh" "$bare" "$release/oj_core_j1c_bun3d_j_aj7.glb" aj70 aj61 aj62
