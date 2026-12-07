#!/bin/bash
# r27/render_x.sh : r26x1 (r27bn look) and r27x1 on r27/r27sx/godot (ternary-switch variant of aw12sliver paint_lash), identical w/b/t lists
cd /home/jade/Documents/vibesong/work/max_r1
for set in w b t; do for t in r27bn r27x1; do r27/r27sx/godot/render.sh build/$t.glb tmp/r27/sh/_$set.json tmp/r27/ox_$t build/${t}_look.json > r27/log/renderx_${t}_$set.log 2>&1; done; done; echo ALLDONE
