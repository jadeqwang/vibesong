#!/bin/bash
set -eu
cd "$(dirname "$0")"
export TMPDIR="$PWD/tmp" OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
tag=$1
if [ "${2:-}" != locked ]; then
    exec ../../../../tools/collab/gpu_yield.sh ./gpu.sh ./score.sh "$tag" locked
fi
# One acquisition for 13 neutral/expression views and the same 13 masked scores.
../../.venv/bin/python ac_run15.py "$tag"
../../.venv/bin/python ac_run15.py "$tag" "build/${tag}_expr_shots.json"
../../.venv/bin/python ac_masked.py "$tag"
../../.venv/bin/python ac_cells.py "$tag"
../../.venv/bin/python ac_cells.py "${tag}_m"
