import bpy, sys, numpy as np, collections
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    me = o.data; vg = {g.index: g.name for g in o.vertex_groups}; P = np.array([v.co[:] for v in me.vertices])
    if not len(P): continue
    # face front box (Jade faces -Y in blender z-up)
    m = (P[:, 2] > 1.40) & (P[:, 2] < 1.50) & (P[:, 1] < -0.03) & (np.abs(P[:, 0]) < 0.07)
    c = collections.Counter()
    for i in np.where(m)[0]:
        for g in me.vertices[i].groups:
            if g.weight > 0.01: c[vg[g.group]] += 1
    print(o.name, 'face-front verts', int(m.sum()), c.most_common(8))
    if m.sum():
        ymin = P[m, 1].min(); print('  frontmost y', round(float(ymin), 4))
