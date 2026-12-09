#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export TMPDIR="$PWD/tmp" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
viewer=${VIEWER:-tmp/godot}
mkdir -p "$3"
exec systemd-run --user --scope --quiet -p MemoryMax=4500M -p MemorySwapMax=256M \
 ../../../../tools/collab/gpu_yield.sh flock /tmp/vibesong-gpu.lock timeout 900 \
 ~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64 --position 7680,2160 --path "$viewer" -- \
 --glb "$(realpath "$1")" --shots "$(realpath "$2")" --out "$(realpath "$3")" --look "$(realpath "${4:-../opus_j5/audit/aj_look.json}")"
