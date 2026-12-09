#!/bin/bash
# usage: render.sh GLB_TAG_OR_PATH MODE [OUTTAG]   (modes as astra_max3/render.sh)
set -euo pipefail
source "$(dirname "$0")/env.sh"
tag=$1; mode=$2; otag=${3:-$(basename "$tag" .glb)}
glb=$tag; [[ -f $glb ]] || glb=build/$tag.glb
ref=../astra_max2/audit
case "$mode" in
basebody) cam=../astra_body/audit/ab2/body_cam.json; look=../collab_clothes/audit/xmc_look.json;;
scored|scored_id) cam=../collab_clothes/neck_fable/audit/scored_xmn20.json; look=../collab_clothes/audit/xmc_look.json
[[ $mode != scored_id ]] || look=../collab_clothes/audit/xmc_look_id.json;;
*) cam=$ref/am49_$mode.json; look=$LOOK
[[ ! -f ../astra_max3/audit/am59_$mode.json ]] || cam=../astra_max3/audit/am59_$mode.json;;
esac
out=audit/$otag/$mode
mkdir -p "$out"
"$GATE" ../astra_hair/godot/render.sh "$glb" "$cam" "$out" "$look" >"$out/render.log" 2>&1
ls "$out"/*.png | wc -l
