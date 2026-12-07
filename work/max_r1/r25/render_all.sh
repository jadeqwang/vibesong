#!/bin/bash
# r25/render_all.sh TAG.. (copy of r24): r25b (=r24x1) on live godot (unless NOBASE), TAGs on r25/r25s/godot; sets w/b/t from tmp/r25/sh (identical shot lists)
cd /home/jade/Documents/vibesong/work/max_r1
for set in ${SETS:-w b t}; do
  [ -n "$NOBASE" ] || godot/render.sh build/r25b.glb tmp/r25/sh/_$set.json tmp/r25/o_r25b build/r25b_look.json > r25/log/render_r25b_$set.log 2>&1
  for t in "$@"; do r25/r25s/godot/render.sh build/$t.glb tmp/r25/sh/_$set.json tmp/r25/o_$t build/${t}_look.json > r25/log/render_${t}_$set.log 2>&1; done
done
echo ALLDONE
