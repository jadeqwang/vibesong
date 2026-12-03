#!/usr/bin/env bash
# (v2) per-export index maps for a verse-2 oracle export (engine/checkpoints/native_verse2_world.md):  tools/v2_maps.sh world_v2a
#   out/oracle_map_<W>.json  first-half native objects (godot_look/world indices) -> <W>        (tools/oracle_map.py)
#   out/native_map_<W>.json  half-2 natives: k8ground (tools/k8ground_map.py) + room2 / roomb / v2yi (tools/v2_map.py, + parity table)
# (the FX unit's map, if any, is out/native_map_<W>_fx.json: render_v2.sh appends it)
set -e; cd "$(dirname "$0")/.."; W=$1; PY=../../.venv/bin/python; G=~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64
python3 tools/oracle_map.py ../godot_look/world ../drop_oracle/$W out/oracle_map_$W.json
# P.burst (99) / P.sparks (100) have the same signature: an export that holds only one of them (room 2 runs P.burst, room B P.sparks)
# gets both mapped onto it -> keep the room's own (world_v2a: burst, world_v2b: sparks)
python3 -c "import json,sys; W=sys.argv[1]; p='out/oracle_map_%s.json'%W; m=json.load(open(p)); d=m.get('99')==m.get('100')!=None; d and m.pop('100' if W=='world_v2a' else '99'); json.dump(m,open(p,'w')); print('burst/sparks duplicate fixed' if d else 'burst/sparks ok')" $W
[ -f out/geo/k8g.json ] || $G --headless --path . -s tools/build_world.gd -- --groups k8ground --dump out/geo/k8g > /dev/null
$PY tools/k8ground_map.py out/geo/k8g --world ../drop_oracle/$W --no-write --map out/k8g_map_$W.json | tail -2
$G --headless --path . -s tools/build_world.gd -- --groups room2,room2_letters,room2_flowers,roomb,v2yi --dump out/geo/v2w > /dev/null
$PY tools/v2_map.py out/geo/v2w ../drop_oracle/$W out/v2w_map_$W.json --json out/geo/v2w_diff_$W.json
python3 -c "import json,sys; a=json.load(open('out/k8g_map_$W.json')); a.update(json.load(open('out/v2w_map_$W.json'))); json.dump(a, open('out/native_map_$W.json','w'), indent=0); print('native map', len(a))"
