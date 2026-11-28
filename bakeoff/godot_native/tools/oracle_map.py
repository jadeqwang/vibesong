# Map object indices between two engine exports of the same act-3 scene (e.g. bakeoff/godot_look/world = 81.4-86.38, the index
# space of the native builders' "oracle" field, and bakeoff/turn_join/world = 81.30-83.00). Both manifests list a subset of the
# same scene.traverse() order, so objects are aligned in order by signature (path, kind, ntri0, instance total, material key/type).
#   python3 tools/oracle_map.py ../godot_look/world ../turn_join/world out/oracle_map_turn_join.json
import json, sys
A = json.load(open(sys.argv[1] + '/manifest.json')); B = json.load(open(sys.argv[2] + '/manifest.json'))
def sig(m, o):
    M = m['mats'][o['mats'][0]]; return (o['path'], o['kind'], o['ntri0'], (o.get('inst') or {}).get('total'), (M.get('key') or '')[:40], M['type'])
sa = [sig(A, o) for o in A['objs']]; sb = [sig(B, o) for o in B['objs']]; j = 0; mp = {}
for i, s in enumerate(sa):
    k = j
    while k < len(sb) and sb[k] != s: k += 1
    if k < len(sb): mp[i] = k; j = k + 1
# second pass (gw2): an A object the in-order alignment skipped takes a still-unmatched B object with the same signature
# (lazily built sprite-voxel frames, e.g. the chute figures, are created in a different order in each export)
used = set(mp.values())
for i, s in enumerate(sa):
    if i in mp: continue
    k = next((k for k in range(len(sb)) if k not in used and sb[k] == s), None)
    if k is not None: mp[i] = k; used.add(k)
inv = set(mp.values())
print('matched', len(mp), '| B objects without a match:', [(k, B['objs'][k]['path'], B['objs'][k]['nv']) for k, o in enumerate(B['objs']) if o.get('use', True) and k not in inv])
json.dump({str(k): v for k, v in mp.items()}, open(sys.argv[3], 'w'))
