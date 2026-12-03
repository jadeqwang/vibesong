import bpy, sys, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0]); arm = bpy.data.objects['Armature']; body = bpy.data.objects['body']; me = body.data
vg = {g.index: g.name for g in body.vertex_groups}; P = np.array([v.co[:] for v in me.vertices])
for side in ('Left', 'Right'):
    aw = np.zeros(len(P))
    for v in me.vertices:
        for g in v.groups:
            n = vg[g.group]
            if n.startswith(side + 'Hand') or n == side + 'ForeArm': aw[v.index] += g.weight
    b = arm.data.bones; E = np.array(b[side + 'ForeArm'].head_local); W = np.array(b[side + 'Hand'].head_local)
    ax = (W - E) / np.linalg.norm(W - E); s = (P - W) @ ax; rc = np.linalg.norm((P - W) - np.outer(s, ax), axis=1)
    print(side)
    for lo in np.arange(-0.05, 0.03, 0.0025):
        k = (aw > 0.3) & (rc < 0.075) & (s >= lo) & (s < lo + 0.0025)
        if k.sum(): print(f'  {lo*100:+.2f} n{k.sum():4d} rc p10 {np.percentile(rc[k],10)*100:.2f} p50 {np.median(rc[k])*100:.2f} p90 {np.percentile(rc[k],90)*100:.2f}')
