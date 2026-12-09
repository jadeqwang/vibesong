#!/bin/bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
tag=$1; mode=$2; ref=../astra_max2/audit
case "$mode" in
basebody) cam=../astra_body/audit/ab2/body_cam.json; look=../collab_clothes/audit/xmc_look.json;;
scored|scored_id) cam=../collab_clothes/neck_fable/audit/scored_xmn20.json; look=../collab_clothes/audit/xmc_look.json
[[ $mode != scored_id ]] || look=../collab_clothes/audit/xmc_look_id.json;;
*) cam=$ref/am49_$mode.json; look=$LOOK
[[ ! -f audit/${tag}_$mode.json ]] || cam=audit/${tag}_$mode.json;;
esac
out=audit/$tag/$mode
mkdir -p "$out"
"$GATE" ../astra_hair/godot/render.sh build/$tag.glb "$cam" "$out" "$look" >"$out/render.log" 2>&1
"$PY" - "$cam" "$out" <<'END'
from PIL import Image
from pathlib import Path
import sys,json
for s in json.load(open(sys.argv[1])):
 with Image.open(Path(sys.argv[2])/(s['name']+'.png')) as im:
  assert im.size==tuple(s.get('size',s.get('res',[960,960])))
  im.verify()
END
