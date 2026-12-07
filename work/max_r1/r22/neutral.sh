#!/bin/bash
# r22/neutral.sh : r21x1 on the installed aw7 runtime (live godot), same shot lists as tmp/r22/o_r21x1 (pre-install) + scored main shots
cd /home/jade/Documents/vibesong/work/max_r1
for set in w b; do godot/render.sh build/r21x1.glb tmp/r22/sh/_$set.json tmp/r22/o_neutral build/r21x1_look.json > r22/log/neutral_$set.log 2>&1; done
godot/render.sh build/r21x1.glb metric/out/r22base/shots.json tmp/r22/o_neutral_scored build/r21x1_look.json > r22/log/neutral_scored.log 2>&1
echo NEUTRALDONE
