#!/bin/bash
# r21/render_all.sh : base r20x1 on live godot, cand r21m on the patched copy r21/r21m/godot; sets w/s/b from tmp/r21/sh
cd /home/jade/Documents/vibesong/work/max_r1
for set in w s b; do
  godot/render.sh build/r20x1.glb tmp/r21/sh/_$set.json tmp/r21/o_r20x1 build/r20x1_look.json > r21/log/render_r20x1_$set.log 2>&1
  r21/r21m/godot/render.sh build/r21m.glb tmp/r21/sh/_$set.json tmp/r21/o_r21m build/r21m_look.json > r21/log/render_r21m_$set.log 2>&1
done
echo ALLDONE
