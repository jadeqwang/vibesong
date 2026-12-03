#!/usr/bin/env bash
# act3 smooth cast, verse 2: blocking stills of the native Godot verse 2 (W unit's exports world_v2a / world_v2b + native behaviour)
# with the smooth cast, beside the master frames (bakeoff/godot_native/out/v2/master/f%04d.png, f(k+1) = 94.2 + k/30).
#   tools/v2_stills.sh <tag> ["i,i,.." for v2a] ["i,i,.." for v2b]    (export index i: v2a t = 94.2333 + i/30, v2b t = 101.0 + i/30)
# Each Godot run takes the GPU lock itself. Output: godot_native/out/<tag>_v2a|_v2b/show/f%04d.png + act3_cast/out/<tag>_sheet.jpg
set -e; cd "$(dirname "$0")/../../godot_native"; TAG=$1; FA=${2:-8,29,47,59,143,188}; FB=${3:-12,66,87,105,132,141,165}
G=~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64
GARGS=$(python3 -c "import json,sys;print(json.load(open('look/presets_v7_snapshot.json'))[sys.argv[1]]['gargs'])" "${PRESET:-v8}")
for W in world_v2a world_v2b; do
  FR=$FA; [ $W = world_v2b ] && FR=$FB; [ -z "$FR" ] && continue
  MAPS=""; [ -f out/oracle_map_$W.json ] && MAPS="--oracle_map out/oracle_map_$W.json"
  NM=$(ls out/native_map_${W}*.json 2>/dev/null | paste -sd, -); [ -n "$NM" ] && MAPS="$MAPS --native_map $NM"
  OD=out/${TAG}_${W#world_}; mkdir -p $OD
  flock /tmp/vibesong-gpu.lock timeout 3000 $G --position 7680,2160 --path . --fixed-fps 240 -- --cam show --out $OD --frames $FR --preroll 2 \
    --world ../drop_oracle/$W $MAPS --native all --bhv native $GARGS > $OD/render_show.log 2>&1 || echo "render $W failed (see $OD/render_show.log)"
done
/home/jade/Documents/vibesong/.venv/bin/python - "$TAG" "$FA" "$FB" <<'EOF'
import sys, os
from PIL import Image, ImageDraw
tag, fa, fb = sys.argv[1], sys.argv[2], sys.argv[3]; rows = []
for W, fr, t0 in (('v2a', fa, 94.2333), ('v2b', fb, 101.0)):
    for i in [int(x) for x in fr.split(',') if x]:
        t = t0 + i / 30; k = round((t - 94.2) * 30) + 1
        g = f'out/{tag}_{W}/show/f{i:04d}.png'; m = f'out/v2/master/f{k:04d}.png'
        if os.path.exists(g) and os.path.exists(m): rows.append((t, Image.open(m).convert('RGB').resize((640, 360)), Image.open(g).convert('RGB').resize((640, 360))))
S = Image.new('RGB', (1280, 360 * max(1, len(rows))))
for r, (t, a, b) in enumerate(rows):
    S.paste(a, (0, 360 * r)); S.paste(b, (640, 360 * r)); ImageDraw.Draw(S).text((8, 360 * r + 8), f'{t:.3f} master | godot smooth', fill=(255, 255, 0))
S.save(f'../act3_cast/out/{tag}_sheet.jpg', quality=85); print('sheet', len(rows), 'rows')
EOF
