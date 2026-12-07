#!/bin/bash
# usage: render.sh TAG GLB SHOTS.json  -> neck_fable/audit/out/TAG/<shots name>/   (GPU-yield gate + Opus's isolated Godot copy, read-only use)
D=/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes; TAG=$1; GLB=$2; S=$3; N=$(basename $S .json)
mkdir -p $D/neck_fable/audit/out/$TAG/$N
/home/jade/Documents/vibesong/tools/collab/gpu_yield.sh $D/godot_xmc/render.sh $GLB $S $D/neck_fable/audit/out/$TAG/$N /home/jade/Documents/vibesong/work/max_r1/build/r24x1_look.json
echo "RENDER_DONE $TAG $N $(ls $D/neck_fable/audit/out/$TAG/$N | wc -l)"
