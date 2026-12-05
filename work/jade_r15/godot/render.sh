#!/bin/bash
# usage: [SPRING=spring_bones.json] render.sh GLB SHOTS.json OUTDIR [LOOK.json]
D=$(cd "$(dirname "$0")" && pwd)
export TMPDIR=/home/jade/Documents/vibesong/work/jade_r15/tmp; mkdir -p $TMPDIR   # r20: /tmp tmpfs is full, scratch on disk
L=""; [ -n "$4" ] && L="--look $(realpath $4)"; [ -n "$SPRING" ] && L="$L --spring $(realpath $SPRING)"
flock /tmp/vibesong-gpu.lock timeout 900 ~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64 --position 7680,2160 --path "$D" -- --glb "$(realpath $1)" --shots "$(realpath $2)" --out "$(realpath -m $3)" $L 2>&1 | grep -vE "^$|Godot Engine|Vulkan|OpenGL" | head -30
