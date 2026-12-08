#!/bin/bash
# head proof (canonical scorer, 9 head shots) for TAG GLB: proof_head.py + cells.py, low priority, RAM capped
cd "$(dirname "$0")"
export TMPDIR=$PWD/tmp OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
systemd-run --user --scope --quiet -p MemoryMax=7500M -p MemorySwapMax=512M /home/jade/Documents/vibesong/tools/collab/gpu_yield.sh ../../jade_r15/.venv/bin/python proof_head.py "$1" "$(realpath $2)" /home/jade/Documents/vibesong/work/jade_r15/tmp/opus_j5/audit/aj_look.json > proof/$1.log 2>&1
../../jade_r15/.venv/bin/python cells.py proof/$1/scores.json
