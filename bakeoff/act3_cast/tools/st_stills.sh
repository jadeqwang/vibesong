#!/usr/bin/env bash
# act3 smooth cast, STAGE + T1: blocking stills of the native Godot stage (W unit's export world_st + native behaviour) with the smooth cast,
# beside the master frames (bakeoff/godot_native/out/st/master/s%04d.png, export index i -> s = i + 75, t = 109.6333 + i/30).
#   tools/st_stills.sh <tag> ["i,i,.."]   (takes the GPU lock itself). Output: godot_native/out/<tag>_st/show/f%04d.png + act3_cast/out/<tag>_sheet.jpg
set -e; cd "$(dirname "$0")/../../godot_native"; TAG=$1; FR=${2:-3,15,24,36,45,55,62,72,84}
G=~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64
GARGS=$(python3 -c "import json,sys;print(json.load(open('look/presets_v7_snapshot.json'))[sys.argv[1]]['gargs'])" "${PRESET:-v8}")
W=world_st; MAPS=""; [ -f out/oracle_map_$W.json ] && MAPS="--oracle_map out/oracle_map_$W.json"
NM=$(ls out/native_map_${W}*.json 2>/dev/null | paste -sd, -); [ -n "$NM" ] && MAPS="$MAPS --native_map $NM"
OD=out/${TAG}_st; mkdir -p $OD
flock /tmp/vibesong-gpu.lock timeout 3000 $G --position 7680,2160 --path . --fixed-fps 240 -- --cam show --out $OD --frames $FR --preroll 2 \
  --world ../drop_oracle/$W $MAPS --native all --bhv native $GARGS > $OD/render_show.log 2>&1 || echo "render failed (see $OD/render_show.log)"
/home/jade/Documents/vibesong/.venv/bin/python - "$TAG" "$FR" <<'PY'
import sys, os
from PIL import Image, ImageDraw
tag, fr = sys.argv[1], sys.argv[2]; rows = []
for i in [int(x) for x in fr.split(',') if x]:
    g = f'out/{tag}_st/show/f{i:04d}.png'; m = f'out/st/master/s{i + 75:04d}.png'
    if os.path.exists(g) and os.path.exists(m): rows.append((i + 75, Image.open(m).convert('RGB').resize((640, 360)), Image.open(g).convert('RGB').resize((640, 360))))
S = Image.new('RGB', (1280, 360 * max(1, len(rows))))
for r, (s, a, b) in enumerate(rows):
    S.paste(a, (0, 360 * r)); S.paste(b, (640, 360 * r)); ImageDraw.Draw(S).text((8, 360 * r + 8), f's{s} t {109.6333 + (s - 75) / 30:.3f} master | godot smooth', fill=(255, 255, 0))
S.save(f'../act3_cast/out/{tag}_sheet.jpg', quality=85); print('sheet', len(rows), 'rows')
PY
