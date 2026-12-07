#!/bin/bash
# r24/render_all.sh TAG.. : r24b (=r23x1) on live godot (unless NOBASE), TAGs on r24/r24s/godot; sets w/b/t from tmp/r24/sh (identical shot lists)
cd /home/jade/Documents/vibesong/work/max_r1
for set in ${SETS:-w b t}; do
  [ -n "$NOBASE" ] || godot/render.sh build/r24b.glb tmp/r24/sh/_$set.json tmp/r24/o_r24b build/r24b_look.json > r24/log/render_r24b_$set.log 2>&1
  for t in "$@"; do r24/r24s/godot/render.sh build/$t.glb tmp/r24/sh/_$set.json tmp/r24/o_$t build/${t}_look.json > r24/log/render_${t}_$set.log 2>&1; done
done
echo ALLDONE
