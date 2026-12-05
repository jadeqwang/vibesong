# (hair2 copy of jade_r15/hair3/earchk.py + breakdown by UV kind) blender -b ../build/TAG.blend -P earchk.py -- hair.blend : hair verts inside / within 2 mm of the ear of that face build (rest pose)
import bpy, sys, numpy as np
from mathutils.bvhtree import BVHTree
hb = sys.argv[sys.argv.index('--') + 1]
b = bpy.data.objects['Body']; me = b.data; W = np.array(b.matrix_world)
gi = b.vertex_groups['ears'].index if 'ears' in b.vertex_groups else None
print('EAR groups', [g.name for g in b.vertex_groups if 'ear' in g.name.lower()][:6])
V = np.array([v.co for v in me.vertices]); V = V @ W[:3, :3].T + W[:3, 3]
w = np.array([max([g.weight for g in v.groups if g.group == gi] + [0]) for v in me.vertices]) if gi is not None else np.zeros(len(V))
ear = w > 0.5; print('EAR verts', int(ear.sum()), 'bbox R', V[ear & (V[:, 0] > 0)].min(0).round(3), V[ear & (V[:, 0] > 0)].max(0).round(3))
polys = [tuple(p.vertices) for p in me.polygons if all(ear[i] for i in p.vertices)]
bvh = BVHTree.FromPolygons([tuple(v) for v in V], polys)
import os
if os.environ.get('EAROUT'): np.savez(os.environ['EAROUT'], V=V, P=np.array([p for p in polys if len(p) == 3] or [(0, 0, 0)]), Q=np.array([p for p in polys if len(p) == 4] or [(0, 0, 0, 0)]))
with bpy.data.libraries.load(hb) as (f, t): t.objects = ['JadeHair']
h = t.objects[0]; H = np.array([v.co for v in h.data.vertices]); n_in = 0; n_near = 0; ins = []; dins = []
for vi, p in enumerate(H):
    if not (1.40 < p[2] < 1.52): continue
    r = bvh.find_nearest(p.tolist(), 0.02)
    if r[0] is None: continue
    loc, nr, _, d = r
    if (np.array(p) - np.array(loc)) @ np.array(nr) < 0 and d > 0.0005: n_in += 1; ins.append(vi); dins.append(d)
    elif d < 0.002: n_near += 1
print('EARCHK inside', n_in, 'within2mm', n_near)

uvx = np.zeros(len(H)); me = h.data
for l in me.loops: uvx[l.vertex_index] = me.uv_layers[0].data[l.index].uv[0]
k = uvx[ins] if ins else np.array([])
print('EARCHK inside by kind: mass', int(((k >= 1000) & (k < 2000)).sum()), 'cap', int(((k >= 2000) & (k < 3000)).sum()), 'lock', int((k >= 3000).sum()), 'old', int((k < 500).sum()))
print('EARCHK inside AND within 5 mm of an ear face (real ear penetration):', int((np.array(dins) < 0.005).sum()) if dins else 0)
if ins: print('EARCHK inside depth mm p50 %.1f max %.1f' % (1000 * np.median(dins), 1000 * max(dins)), 'xyz sample', np.round(H[ins[:5]], 3).tolist())
