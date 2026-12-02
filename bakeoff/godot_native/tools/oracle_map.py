# Map object indices between two engine exports of the same act-3 scene (e.g. bakeoff/godot_look/world = 81.4-86.38, the index
# space of the native builders' "oracle" field, and bakeoff/turn_join/world = 81.30-83.00). Both manifests list a subset of the
# same scene.traverse() order, so objects are aligned in order by signature (path, kind, ntri0, instance total, material key/type).
#   python3 tools/oracle_map.py ../godot_look/world ../turn_join/world out/oracle_map_turn_join.json
import json, sys
A = json.load(open(sys.argv[1] + '/manifest.json')); B = json.load(open(sys.argv[2] + '/manifest.json'))
def sig(m, o):
    M = m['mats'][o['mats'][0]]; return (o['path'], o['kind'], o['ntri0'], (o.get('inst') or {}).get('total'), (M.get('key') or '').replace('|k8', '')[:40], M['type'])   # (drop) half-2 keys gain '|k8'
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
# --xz (drop export): same-signature objects whose export-time x/z differ (e.g. turnProps switches / lips / pings, all 24-vertex
# boxes with one material) are re-assigned to the same-signature B object nearest in x/z (ties keep the in-order match)
if '--xz' in sys.argv:
    xz = lambda o: (o['matrix'][12], o['matrix'][14])
    gA, gB = {}, {}
    for i, sg in enumerate(sa): gA.setdefault(sg, []).append(i)
    for k, sg in enumerate(sb): gB.setdefault(sg, []).append(k)
    for sg, As in gA.items():
        Bs = gB.get(sg, [])
        if len(As) < 2 or not Bs or len(set(xz(A['objs'][i]) for i in As)) < 2: continue   # only groups told apart by position
        pairs = sorted((abs(xz(A['objs'][i])[0] - xz(B['objs'][k])[0]) + abs(xz(A['objs'][i])[1] - xz(B['objs'][k])[1]), i, k) for i in As for k in Bs)
        for i in As: mp.pop(i, None)
        ua, ub = set(), set()
        for d, i, k in pairs:
            if d > 5 or i in ua or k in ub: continue
            mp[i] = k; ua.add(i); ub.add(k)
# Burst particle meshes (props.js Burst: InstancedMesh, count rewritten per frame, so 'total' differs between exports): pair them
# by their order in each export's bursts.json (P.burst, P.sparks, ...), when both exports list them
import os
pa, pb = [os.path.join(d, 'bursts.json') for d in sys.argv[1:3]]
if os.path.exists(pa) and os.path.exists(pb):
    ua = [x['uuid'] for x in json.load(open(pa))['s'][0]]; ub = [x['uuid'] for x in json.load(open(pb))['s'][0]]
    ia = {o['uuid']: i for i, o in enumerate(A['objs'])}; ib = {o['uuid']: k for k, o in enumerate(B['objs'])}
    for x, y in zip(ua, ub):
        if x in ia and y in ib: mp[ia[x]] = ib[y]
inv = set(mp.values())
print('matched', len(mp), '| B objects without a match:', [(k, B['objs'][k]['path'], B['objs'][k]['nv']) for k, o in enumerate(B['objs']) if o.get('use', True) and k not in inv])
json.dump({str(k): v for k, v in mp.items()}, open([x for x in sys.argv[3:] if not x.startswith('--')][0], 'w'))
