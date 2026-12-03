import bpy, sys, numpy as np, collections
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0]); k = float(a[1])
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    me = o.data; vg = {g.index: g.name for g in o.vertex_groups}; P = np.array([v.co[:] for v in me.vertices]); n = len(P)
    E = np.array([e.vertices[:] for e in me.edges]); S = np.zeros((n, 3)); C = np.zeros(n); L = np.zeros(n)
    np.add.at(S, E[:, 0], P[E[:, 1]]); np.add.at(S, E[:, 1], P[E[:, 0]]); np.add.at(C, E[:, 0], 1); np.add.at(C, E[:, 1], 1)
    el = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1); np.add.at(L, E[:, 0], el); np.add.at(L, E[:, 1], el)
    C = np.maximum(C, 1); D = np.linalg.norm(P - S / C[:, None], axis=1); ml = L / C
    sp = (D > k * ml) & (D > 0.0015) & (C >= 3)
    dom = collections.Counter()
    for i in np.where(sp)[0]:
        g = max(me.vertices[i].groups, key=lambda g: g.weight, default=None); dom[vg[g.group] if g else '-'] += 1
    eye = sp & (P[:, 2] > 1.42) & (P[:, 2] < 1.48) & (P[:, 1] < -0.03)
    print(o.name, 'spikes', int(sp.sum()), 'eye-box', int(eye.sum()), dom.most_common(12))
