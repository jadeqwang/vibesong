#!/usr/bin/env bash
# (st) per-export index maps for the stage oracle export world_st (engine/checkpoints/native_stage_world.md):  tools/st_maps.sh [world_st]
#   out/oracle_map_<W>.json  first-half native objects (godot_look/world indices: props_mesa stage disc / seats / arch, ...) -> <W>
#   out/native_map_<W>.json  half-2 natives: k8ground (tools/k8ground_map.py) + the SYNTAX books (st_w.gd: _cover / _lab0 / _lab1 -> the
#                            book body / label records; _pages unmapped, behaviour-driven)
#   data/st/book_label<i>.png  the books' title canvases (props.js textTexture), read back from <W>/png
# (the FX unit's map, if any, is out/native_map_<W>_fx.json: render_st.sh appends it). world_v2c (s1-s2): tools/v2_maps.sh world_v2c.
set -e; cd "$(dirname "$0")/.."; W=${1:-world_st}; PY=../../.venv/bin/python; G=~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64
python3 tools/oracle_map.py ../godot_look/world ../drop_oracle/$W out/oracle_map_$W.json
# P.burst (99) / P.sparks (100) share a signature: the stage window runs P.burst (book dust); P.sparks is idle -> keep burst
python3 -c "import json,sys; p='out/oracle_map_%s.json'%sys.argv[1]; m=json.load(open(p)); d=m.get('99')==m.get('100')!=None; d and m.pop('100'); json.dump(m,open(p,'w')); print('burst/sparks duplicate fixed' if d else 'burst/sparks ok')" $W
[ -f out/geo/k8g.json ] || flock /tmp/vibesong-gpu.lock $G --headless --path . -s tools/build_world.gd -- --groups k8ground --dump out/geo/k8g > /dev/null
$PY tools/k8ground_map.py out/geo/k8g --world ../drop_oracle/$W --no-write --map out/k8g_map_$W.json | tail -2
python3 - "$W" <<'PY'
import json, sys, shutil
W = sys.argv[1]; m = json.load(open('../drop_oracle/%s/manifest.json' % W)); O = m['objs']; mats = m['mats']
# the book groups: a 24-vertex box body with 6 groups and materials [pages, cover, pages, pages, cover, cover], then its two labels
books = [i for i, o in enumerate(O) if o['nv'] == 24 and len(o['mats']) == 6 and o['mats'][0] == o['mats'][2] == o['mats'][3] and o['mats'][1] == o['mats'][4] == o['mats'][5] and o['mats'][0] != o['mats'][1]]
assert len(books) == 6, books
out = json.load(open('out/k8g_map_%s.json' % W))
for i, b in enumerate(books):
    for part, k in (('cover', b), ('lab0', b + 1), ('lab1', b + 2)): out['st_book%d_%s' % (i, part)] = [k, O[k]['uuid']]
    tex = mats[O[b + 1]['mats'][0]]['map']; shutil.copy('../drop_oracle/%s/png/%s.png' % (W, tex), 'data/st/book_label%d.png' % i)
json.dump(out, open('out/native_map_%s.json' % W, 'w'), indent=0); print('native map', len(out), 'books at', books)
PY
