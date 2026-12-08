#!/bin/bash
# render.sh GLB SHOTS.json OUTDIR [LOOK]  (gpu_yield gate + isolated godot copy ./godot; default look = pin look)
D=/home/jade/Documents/vibesong/work/jade_r15/tmp/collab_body; L=${4:-/home/jade/Documents/vibesong/work/jade_r15/build/jade_r15_look.json}
mkdir -p $3; /home/jade/Documents/vibesong/tools/collab/gpu_yield.sh $D/godot/render.sh $1 $2 $3 $L
echo "RENDER_DONE $3 $(ls $3 | wc -l)"
