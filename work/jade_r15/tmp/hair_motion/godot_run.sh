#!/bin/bash
# one Godot render call (holds the shared GPU lock). usage: godot_run.sh ANIM.glb CFG.json OUTDIR F0 F1 [spring|nospring]
D=$(cd "$(dirname "$0")" && pwd)
export TMPDIR=/home/jade/Documents/vibesong/work/jade_r15/tmp
S=""; [ "${6:-spring}" = spring ] && S="--spring /home/jade/Documents/vibesong/work/jade_r15/hair3/spring_bones.json"
flock /tmp/vibesong-gpu.lock timeout ${GTO:-900} ~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64 --position 7680,2160 --path "$D/godot" res://motion.tscn -- \
  --glb "$(realpath $1)" --cfg "$(realpath $2)" --out "$(realpath -m $3)" --look /home/jade/Documents/vibesong/work/jade_r15/tmp/astra_body/audit/aj_look.json \
  --f0 $4 --f1 $5 $S 2>&1 | grep -vE "^$|Godot Engine|Vulkan|OpenGL|hair surface" | head -30
