#!/bin/bash
# r22/render_all.sh : base r21x1 on live godot, cand r22a on r22/r22a/godot; sets w/b from tmp/r22/sh (identical shot lists)
cd /home/jade/Documents/vibesong/work/max_r1
for set in w b; do
  godot/render.sh build/r21x1.glb tmp/r22/sh/_$set.json tmp/r22/o_r21x1 build/r21x1_look.json > r22/log/render_r21x1_$set.log 2>&1
  r22/r22a/godot/render.sh build/r22a.glb tmp/r22/sh/_$set.json tmp/r22/o_r22a build/r22a_look.json > r22/log/render_r22a_$set.log 2>&1
done
echo ALLDONE
