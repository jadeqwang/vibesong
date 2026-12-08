#!/bin/bash
# usage: render.sh GLB SHOTS.json OUTDIR [LOOK.json]   (copy of opus_j5/godot; scratch in work/jade_bun/3d/tmp)
D=$(cd "$(dirname "$0")" && pwd)
export TMPDIR=/home/jade/Documents/vibesong/work/jade_bun/3d/tmp; mkdir -p $TMPDIR
L=""; [ -n "$4" ] && L="--look $(realpath $4)"
flock /tmp/vibesong-gpu.lock timeout 900 ~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64 --position 7680,2160 --path "$D" -- --glb "$(realpath $1)" --shots "$(realpath $2)" --out "$(realpath -m $3)" $L 2>&1 | grep -vE "^$|Godot Engine|Vulkan|OpenGL" | grep -v "Shader parameter" | head -40
