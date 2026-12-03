#!/usr/bin/env bash
# (db) per-export index maps for the DANCE BATTLE render (engine/checkpoints/native_battle_world.md "DANCE"):  tools/db_maps.sh
#   world_st (s100-s159): the stage maps (tools/st_maps.sh world_st) are reused as they are
#   world_bt (s160-s356): out/oracle_map_world_bt.json (first-half natives) + out/native_map_world_bt.json (k8ground + the SYNTAX books, like
#   st_maps.sh, + db_w.gd's hide stand-ins on the giant pencil / P.petals / P.sparks records)
set -e; cd "$(dirname "$0")/.."; W=world_bt; PY=../../.venv/bin/python; G=~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64
[ -f out/native_map_world_st.json ] || tools/st_maps.sh world_st
python3 tools/oracle_map.py ../godot_look/world ../drop_oracle/$W out/oracle_map_$W.json
python3 -c "import json,sys; p='out/oracle_map_%s.json'%sys.argv[1]; m=json.load(open(p)); d=m.get('99')==m.get('100')!=None; d and m.pop('100'); json.dump(m,open(p,'w')); print('burst/sparks duplicate fixed' if d else 'burst/sparks ok', m.get('99'), m.get('100'))" $W
[ -f out/geo/k8g.json ] || flock /tmp/vibesong-gpu.lock $G --headless --path . -s tools/build_world.gd -- --groups k8ground --dump out/geo/k8g > /dev/null
$PY tools/k8ground_map.py out/geo/k8g --world ../drop_oracle/$W --no-write --map out/k8g_map_$W.json | tail -2
python3 - "$W" <<'PY'
import json, sys
W = sys.argv[1]; m = json.load(open('../drop_oracle/%s/manifest.json' % W)); O = m['objs']; mats = m['mats']
om = json.load(open('out/oracle_map_%s.json' % W)); taken = {int(v) for v in om.values()}
books = [i for i, o in enumerate(O) if o['nv'] == 24 and len(o['mats']) == 6 and o['mats'][0] == o['mats'][2] == o['mats'][3] and o['mats'][1] == o['mats'][4] == o['mats'][5] and o['mats'][0] != o['mats'][1]]
assert len(books) == 6, books
out = json.load(open('out/k8g_map_%s.json' % W))
for i, b in enumerate(books):
    for part, k in (('cover', b), ('lab0', b + 1), ('lab1', b + 2)): out['st_book%d_%s' % (i, part)] = [k, O[k]['uuid']]
# the giant pencil: 5 meshes after the bursts (body f2c230 / wood / pink tip / ferrule / blue cap)
col = lambda k: [round(c, 3) for c in (mats[O[k]['mats'][0]].get('color') or [0, 0, 0])]
pen = [i for i in range(len(O) - 4) if O[i]['kind'] == 'mesh' and col(i) == [0.888, 0.539, 0.03]]
assert len(pen) == 1, pen
for j in range(5): out['db_hide_pencil%d' % j] = [pen[0] + j, O[pen[0] + j]['uuid']]
# the three Bursts (props.js add order burst / petals / sparks: inst records just before the pencil); petals + sparks -> stand-ins unless
# oracle_map already gives them to a native (burst_burst / burst_sparks)
bs = [pen[0] - 3, pen[0] - 2, pen[0] - 1]; assert all(O[k]['kind'] == 'inst' for k in bs), bs
for name, k in (('db_hide_petals', bs[1]), ('db_hide_sparks', bs[2])):
    if k in taken: print(name, 'record', k, 'already mapped by oracle_map'); continue
    out[name] = [k, O[k]['uuid']]
json.dump(out, open('out/native_map_%s.json' % W, 'w'), indent=0); print('native map', len(out), 'books at', books, 'pencil', pen[0], 'bursts', bs, 'oracle burst->', om.get('99'))
PY
