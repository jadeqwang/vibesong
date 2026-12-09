#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
source env.sh
t=$1; dest=$2
for s in render render_expr; do
  ../../../../tools/collab/gpu_yield.sh godot/render.sh "build/$t.glb" "../opus_c3/build/oc02_${s}.json" "metric/out/$dest" ac_look.json >>"tmp/${dest}_replay.log" 2>&1
done
