#!/bin/bash
# r27/render_all.sh TAG.. (copy of r26): r27b (=r26x1) on live godot (unless NOBASE), TAGs on r27/r27s/godot (LIVE=1: TAGs on live godot); sets w/b/t from tmp/r27/sh (identical shot lists)
cd /home/jade/Documents/vibesong/work/max_r1
RT=r27/r27s/godot; [ -n "$LIVE" ] && RT=godot
for set in ${SETS:-w b t}; do
  [ -n "$NOBASE" ] || godot/render.sh build/r27b.glb tmp/r27/sh/_$set.json tmp/r27/o_r27b build/r27b_look.json > r27/log/render_r27b_$set.log 2>&1
  for t in "$@"; do $RT/render.sh build/$t.glb tmp/r27/sh/_$set.json tmp/r27/o_$t build/${t}_look.json > r27/log/render_${t}_$set.log 2>&1; done
done
echo ALLDONE
