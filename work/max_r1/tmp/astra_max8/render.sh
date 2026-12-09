#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export TMPDIR="$PWD/tmp" PYTHONDONTWRITEBYTECODE=1
mkdir -p "$TMPDIR"
(
    flock 9
    [[ -d tmp/viewer ]] || cp -a ../astra_hair/godot tmp/viewer
    grep -qx "window/size/no_focus=true" tmp/viewer/project.godot
) 9>"$TMPDIR/viewer-init.lock"
tag=$1; mode=${2:-scored}
cam=../collab_clothes/neck_fable/audit/scored_xmn20.json
look=../collab_clothes/audit/xmc_look.json
case "$mode" in
 scored_id) look=../collab_clothes/audit/xmc_look_id.json;;
 basebody) cam=../astra_body/audit/ab2/body_cam.json;;
 matchid) cam=../astra_max5/audit/am60_match.json; look=../collab_clothes/audit/xmc_look_id.json;;
 match|eyes) cam=../astra_max5/audit/am60_$mode.json; look=../astra_guitar/ag14_look.json;;
 blinktest|detail2) cam=audit/$mode.json;;
esac
out=audit/$tag/$mode
mkdir -p "$out"
glb=build/$tag.glb
[[ -f "$glb" ]] || glb=../astra_max5/build/$tag.glb
../../../../tools/collab/gpu_yield.sh tmp/viewer/render.sh "$glb" "$cam" "$out" "$look" >"$out/render.log" 2>&1
../../.venv/bin/python - "$cam" "$out" <<'PY'
from pathlib import Path
from PIL import Image
import json,sys
for sh in json.load(open(sys.argv[1])):
 with Image.open(Path(sys.argv[2])/(sh['name']+'.png')) as im:
  assert im.size==tuple(sh.get('res',sh.get('size',[960,960])))
  im.verify()
PY
