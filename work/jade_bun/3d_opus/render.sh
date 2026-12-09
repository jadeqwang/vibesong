#!/bin/bash
# usage: render.sh GLB SHOTS.json OUTDIR [LOOK.json] : low-priority GPU (gpu_yield), RAM capped at 7.5 GB
cd "$(dirname "$0")"; mkdir -p "$3"
exec systemd-run --user --scope --quiet -p MemoryMax=7500M -p MemorySwapMax=512M /home/jade/Documents/vibesong/tools/collab/gpu_yield.sh ./godot/render.sh "$@"
