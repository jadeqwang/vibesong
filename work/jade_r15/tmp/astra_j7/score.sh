#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export TMPDIR="$PWD/tmp" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
tag="$1"
shift
systemd-run --user --scope --quiet -p MemoryMax=4500M -p MemorySwapMax=256M ../../../../tools/collab/gpu_yield.sh flock /tmp/vibesong-gpu.lock ../../.venv/bin/python score_head.py "$tag" "${J7_SCORE_GLB:-build/base.glb}" ../opus_j5/audit/aj_look.json "$@" >"tmp/score_$tag.log" 2>&1
../../.venv/bin/python ../opus_j5/tools/cells.py "audit/proof/$tag/scores.json"
