# recompute "ever visible" over frames with t < 86.38 (the 86.4 frame is the cut to act3.drop) -> manifest objs[].use
import json, sys, collections
W = sys.argv[1]; m = json.load(open(W + '/manifest.json')); fr = json.load(open(W + '/frames.json'))
base = fr['base']['st']; vis = {u: r.get('v', 0) for u, r in base.items()}; ever = set(u for u, v in vis.items() if v)
for f in fr['frames']:
    if not (float(__import__('os').environ.get('TMIN', '-1e9')) <= f['t'] < float(__import__('os').environ.get('TMAX', '86.38'))): continue
    for u, x in f['d'].items():
        if 'v' in x: vis[u] = x['v']
    ever |= set(u for u, v in vis.items() if v)
n = 0; nv = 0
for o in m['objs']:
    o['use'] = o['uuid'] in ever
    if o['use']: n += 1; nv += o['nv']
json.dump(m, open(W + '/manifest.json', 'w'))
print('used objs', n, 'verts', nv, 'of', len(m['objs']))
grp = collections.Counter('/'.join(o['path'].split('/')[:2]) for o in m['objs'] if o['use']); print(grp)
