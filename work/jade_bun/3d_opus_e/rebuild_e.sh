#!/bin/bash
# Bun e from d's release hair (out/hair_d.npz copied from ../3d_astra_d) -> ball.py -> fit_c2 pencils -> GLB -> aj60+aj61 jacket.
set -euo pipefail
cd "$(dirname "$0")"; source env.sh
P="cy=1.582 cz=-.118 rx=.064 ry=.066 rz=.048 lift=.10 ch=.034"
"$PY" ball.py out/hair_e.npz $P
[ "${REFIT:-0}" = 1 ] && systemd-run --user --scope --quiet -p MemoryMax=3G "$PY" fit_c2.py out/hair_e.npz out/pens_kc9.json out/pens_e.json 1.4
"$PY" place_pencils.py out/pens_e.json; "$PY" ferrules.py out/pens_e.json; cp out/pencils.npz out/pencils_e.npz
CAP=0 "$PY" build.py out/hair_e.npz out/pencils_e.npz build/oj_core_j1c_bun3d_e.glb
ln -snf "$(realpath ../../jade_r15/tmp/astra_j6/combine.sh)" tmp/aj6/bin/combine.sh
ln -snf "$(realpath ../../jade_r15/tmp/astra_j6/j6.py)" tmp/aj6/bin/j6.py
ln -snf "$(realpath ../../jade_r15/.venv)" tmp/.venv
tmp/aj6/bin/combine.sh build/oj_core_j1c_bun3d_e.glb build/oj_core_j1c_bun3d_e_aj6.glb aj60 aj61
sha256sum build/oj_core_j1c_bun3d_e.glb build/oj_core_j1c_bun3d_e_aj6.glb
