#!/bin/bash
# r23/render_all.sh TAG.. : r23b (=r22x1) on live godot, TAGs on r23/r23s/godot; sets w/b from tmp/r23/sh (identical shot lists)
cd /home/jade/Documents/vibesong/work/max_r1
for set in w b; do
  [ -n "$NOBASE" ] || godot/render.sh build/r23b.glb tmp/r23/sh/_$set.json tmp/r23/o_r23b build/r23b_look.json > r23/log/render_r23b_$set.log 2>&1
  for t in "$@"; do r23/r23s/godot/render.sh build/$t.glb tmp/r23/sh/_$set.json tmp/r23/o_$t build/${t}_look.json > r23/log/render_${t}_$set.log 2>&1; done
done
echo ALLDONE
