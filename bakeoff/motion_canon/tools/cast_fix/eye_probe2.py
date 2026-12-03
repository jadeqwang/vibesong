import bpy, sys, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0]); o = bpy.data.objects['body']; me = o.data; vg = {g.index: g.name for g in o.vertex_groups}
P = np.array([v.co[:] for v in me.vertices])
for bn in ('Spring_HairL1', 'Spring_HairL2', 'Spring_HairR1', 'Spring_HairR2'):
    gi = o.vertex_groups[bn].index; ids = []; ws = []
    for v in me.vertices:
        for g in v.groups:
            if g.group == gi and g.weight > 0.01: ids.append(v.index); ws.append(g.weight)
    ids = np.array(ids); ws = np.array(ws); Q = P[ids]
    print(bn, len(ids), 'x', Q[:, 0].min().round(3), Q[:, 0].max().round(3), 'y', Q[:, 1].min().round(3), Q[:, 1].max().round(3), 'z', Q[:, 2].min().round(3), Q[:, 2].max().round(3))
    f = Q[:, 1] < -0.04
    print('   front (y<-0.04):', int(f.sum()), 'max w', ws[f].max().round(2) if f.any() else 0, 'z range', Q[f, 2].min().round(3) if f.any() else '-', Q[f, 2].max().round(3) if f.any() else '-', 'x', Q[f,0].min().round(3) if f.any() else '-', Q[f,0].max().round(3) if f.any() else '-')
