#!/bin/bash
set -eu
cd "$(dirname "$0")"
source env.sh
G=/home/jade/Documents/vibesong/tools/collab/gpu_yield.sh
for t; do
  ./turn.sh "$t"
  mkdir -p "metric/out/$t"
  for s in render render_expr; do
    "$G" godot/render.sh "build/$t.glb" "../opus_c3/build/oc02_$s.json" "metric/out/$t" "$PWD/ac_look.json" >> "tmp/${t}_portraits.log" 2>&1
  done
  "$P" ../opus_c3/scripts/oc_faceproof.py "$t" oc5u > "$t.face.log"
done
