#!/bin/bash
# usage: render.sh TAG GLB SHOTS.json  -> audit/out/TAG/<shots name>/
cd "$(dirname "$0")"; n=$(basename $3 .json)
/home/jade/Documents/vibesong/tools/collab/gpu_yield.sh ../godot_xmc/render.sh $2 $3 audit/out/$1/$n /home/jade/Documents/vibesong/work/max_r1/build/r24x1_look.json
