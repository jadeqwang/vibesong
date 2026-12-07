#!/bin/bash
# collab_ear/render_all.sh GLB SHOTDIR OUTDIR LOOK [GODOT_RENDER_SH] : renders every SHOTDIR/b*.json through the low-priority GPU gate.
set -u
G=/home/jade/Documents/vibesong
RS=${5:-$G/work/max_r1/godot/render.sh}
mkdir -p "$3"
for f in "$2"/b*.json; do
  $G/tools/collab/gpu_yield.sh "$RS" "$1" "$f" "$3" "$4"
done
rm -f "$3"/zz_settle.png
