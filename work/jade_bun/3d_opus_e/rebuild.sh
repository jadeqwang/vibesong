#!/bin/bash
# Rebuild from the archived c seat and pencil mesh, with scratch in this turn's directory.
set -euo pipefail
cd "$(dirname "$0")"
source env.sh
./prepare.sh
"$PY" rounded.py out/hair_d.npz
CAP=0 "$PY" build.py out/hair_d.npz out/pencils.npz build/oj_core_j1c_bun3d_d.glb
# combine.sh uses its invocation directory for scratch. Symlinks keep its TMPDIR local.
ln -snf "$(realpath ../../jade_r15/tmp/astra_j6/combine.sh)" tmp/aj6/bin/combine.sh
ln -snf "$(realpath ../../jade_r15/tmp/astra_j6/j6.py)" tmp/aj6/bin/j6.py
ln -snf "$(realpath ../../jade_r15/.venv)" tmp/.venv
tmp/aj6/bin/combine.sh build/oj_core_j1c_bun3d_d.glb build/oj_core_j1c_bun3d_d_aj6.glb aj60 aj61
