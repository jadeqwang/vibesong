#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source env.sh
"$PY" core_check.py
PENS=out/pens_h.json "$PY" check_fit.py out/hair_h.npz > out/fit_h.json
"$PY" tip_check.py
"$PY" phys_check.py out/hair_h.npz
"$PY" seat.py
# combine.sh sets its own TMPDIR. Give that path a local backing directory.
j6=$(realpath ../../jade_r15/tmp/astra_j6)
if command -v bwrap >/dev/null; then
    mkdir -p tmp/j6_scratch
    bwrap --ro-bind / / --dev /dev --proc /proc --bind "$PWD" "$PWD" \
        --bind "$PWD/tmp/j6_scratch" "$j6/tmp" --chdir "$PWD" "$j6/combine.sh" \
        build/oj_core_j1c_bun3d_h.glb tmp/reapplied.glb aj60 aj61
else
    "$PY" "$j6/j6.py" build/oj_core_j1c_bun3d_h.glb tmp/reapplied.glb aj60 aj61
fi
"$PY" mesh_check.py
