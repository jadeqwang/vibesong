#!/bin/bash
# r26/render_all.sh TAG.. (copy of r25): r26b (=r25x1) on live godot (unless NOBASE), TAGs on r26/r26s/godot; sets w/b/t from tmp/r26/sh (identical shot lists)
cd /home/jade/Documents/vibesong/work/max_r1
for set in ${SETS:-w b t}; do
  [ -n "$NOBASE" ] || godot/render.sh build/r26b.glb tmp/r26/sh/_$set.json tmp/r26/o_r26b build/r26b_look.json > r26/log/render_r26b_$set.log 2>&1
  for t in "$@"; do r26/r26s/godot/render.sh build/$t.glb tmp/r26/sh/_$set.json tmp/r26/o_$t build/${t}_look.json > r26/log/render_${t}_$set.log 2>&1; done
done
echo ALLDONE
