# Compare skeleton (joint names, parents, rest TRS), node names, extras, meshes/materials between an original and an exported glb.
import json, struct, sys, numpy as np
def rd(p):
    f = open(p, 'rb'); f.read(12); n, t = struct.unpack('<II', f.read(8)); return json.loads(f.read(n))
def skel(js):
    par = {}
    for i, n in enumerate(js['nodes']):
        for c in n.get('children', []): par[c] = i
    sk = js['skins'][0]; J = sk['joints']
    return {js['nodes'][j]['name']: (js['nodes'][par[j]]['name'] if j in par else None, js['nodes'][j].get('translation', [0, 0, 0]), js['nodes'][j].get('rotation', [0, 0, 0, 1])) for j in J}, [js['nodes'][j]['name'] for j in J]
A, B = rd(sys.argv[1]), rd(sys.argv[2])
sa, oa = skel(A); sb, ob = skel(B)
print('joints', len(sa), len(sb), 'same set', set(sa) == set(sb), 'same order', oa == ob)
print('parent diffs', [(k, sa[k][0], sb[k][0]) for k in sa if k in sb and sa[k][0] != sb[k][0]])
dt = max(np.linalg.norm(np.subtract(sa[k][1], sb[k][1])) for k in sa if k in sb)
dq = max(min(np.linalg.norm(np.subtract(sa[k][2], sb[k][2])), np.linalg.norm(np.add(sa[k][2], sb[k][2]))) for k in sa if k in sb)
print('rest local T max diff m %.2e  R max quat diff %.2e' % (dt, dq))
na = [n.get('name') for n in A['nodes']]; nb = [n.get('name') for n in B['nodes']]
print('nodes', len(na), len(nb), 'missing in B', sorted(set(na) - set(nb))[:20], 'new in B', sorted(set(nb) - set(na))[:20])
print('root extras A', list((A.get('extras') or {}).keys()), 'B', list((B.get('extras') or {}).keys()))
ea = {n['name']: list(n['extras'].keys()) for n in A['nodes'] if n.get('extras')}; eb = {n['name']: list(n['extras'].keys()) for n in B['nodes'] if n.get('extras')}
print('node extras A', ea, '\n           B', {k: v for k, v in eb.items() if k in ea or len(eb) < 15})
print('scene roots A', [A['nodes'][i]['name'] for i in A['scenes'][0]['nodes']], 'B', [B['nodes'][i]['name'] for i in B['scenes'][0]['nodes']])
print('meshes', [m['name'] for m in A['meshes']], [m['name'] for m in B['meshes']])
print('materials', len(A.get('materials', [])), len(B.get('materials', [])), 'morph targets A', sum(len(p.get('targets', [])) for m in A['meshes'] for p in m['primitives']), 'B', sum(len(p.get('targets', [])) for m in B['meshes'] for p in m['primitives']))
print('anims B', [(a['name'], len(a['channels'])) for a in B.get('animations', [])], 'targets', sorted({B['nodes'][c['target']['node']]['name'] for a in B.get('animations', []) for c in a['channels']})[:8], '...')
