#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export TMPDIR="$PWD/tmp" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
tag=$1
exec 8>"$TMPDIR/score.lock"
flock 8
../../../../tools/collab/gpu_yield.sh env CUDA_VISIBLE_DEVICES='' ../../.venv/bin/python ../astra_max2/am_score.py "$tag"
for mode in raw masked; do
    result=$(../../.venv/bin/python ../collab_clothes/audit/xmc_cells.py "audit/canonical/$tag/$mode.json")
    echo "$mode $result"
    [[ "$result" = 'CELLS 39/39 []' ]]
done
