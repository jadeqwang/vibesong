#!/bin/bash
# Score a directory of already-rendered canonical frames.
set -eu
cd "$(dirname "$0")"
source env.sh
export NORENDER=1
systemd-run --user --scope --quiet -p MemoryMax=4200M -p MemorySwapMax=256M \
 ../../../tools/collab/gpu_yield.sh flock /tmp/vibesong-gpu.lock "$PY" proof_head.py "$1" "$(realpath "$2")" ../../jade_r15/tmp/opus_j5/audit/aj_look.json > "proof/$1.log" 2>&1
"$PY" ../3d_opus_i/cells.py "proof/$1/scores.json"
