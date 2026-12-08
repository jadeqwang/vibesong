#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
source am_env.sh
tag=$1; mode=$2
out="audit/$tag/$mode"
case "$mode" in
 basebody) cam=../astra_body/audit/ab2/body_cam.json;look=../collab_clothes/audit/xmc_look.json;;
 scored|scored_id) cam=../collab_clothes/neck_fable/audit/scored_xmn20.json;look=../collab_clothes/audit/xmc_look.json
 [[ "$mode" != scored_id ]] || look=../collab_clothes/audit/xmc_look_id.json;;
 *) cam="audit/${tag}_$mode.json"; look=$LOOK;;
esac
mkdir -p "$out"
"$GATE" "$VIEW" "build/$tag.glb" "$cam" "$out" "$look" >"$out/render.log" 2>&1
"$PY" - "$cam" "$out" <<'PY'
from PIL import Image
from pathlib import Path
import sys,json
for s in json.load(open(sys.argv[1])):
 with Image.open(Path(sys.argv[2])/(s['name']+'.png')) as i:
  assert i.size==tuple(s.get('size',s.get('res',[960,960])));i.verify()
PY
