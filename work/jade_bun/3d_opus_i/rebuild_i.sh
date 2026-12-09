#!/bin/bash
# Rebuild bun i from h's sources: h hair with part marks -> sculpt_i -> (REFIT=1: c2 fit) -> pencils -> bare GLB -> aj7 jacket tags.
set -euo pipefail
cd "$(dirname "$0")"
source env.sh
"$PY" sculpt_h_marked.py --output tmp/hair_h_re.npz
"$PY" sculpt_i.py --output out/hair_i.npz --back .014 --scale 1.1 --sz 1.3 --t0 .035 --t1 .018 --cr_depth 0 --kr0 .045 --kr1 .075 --kr_up .05 --lift .012
if [[ ${REFIT:-0} == 1 ]]; then
  OCC=1 NTRY=18000 systemd-run --user --scope --quiet -p MemoryMax=2900M "$PY" fit_h.py out/hair_i.npz ../3d_astra_f/out/pens_f.json out/pens_i.json 1.4
fi
"$PY" place_pencils.py out/pens_i.json; "$PY" ferrules.py out/pens_i.json
"$PY" build_i.py out/hair_i.npz out/pencils.npz build/oj_core_j1c_bun3d_i.glb
j7=$(realpath ../../jade_r15/tmp/astra_j7); mkdir -p tmp/j7_scratch
bwrap --ro-bind / / --dev /dev --proc /proc --bind "$PWD" "$PWD" --bind "$PWD/tmp/j7_scratch" "$j7/tmp" --chdir "$PWD" \
  "$j7/combine.sh" build/oj_core_j1c_bun3d_i.glb build/oj_core_j1c_bun3d_i_aj7.glb aj70 aj61 aj62
