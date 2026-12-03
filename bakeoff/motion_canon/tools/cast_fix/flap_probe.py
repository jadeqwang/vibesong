import bpy, sys, numpy as np, collections
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0]); arm = bpy.data.objects['Armature']; body = bpy.data.objects['body']; me = body.data
vg = {g.index: g.name for g in body.vertex_groups}; P = np.array([v.co[:] for v in me.vertices])
vm = {}
for p in me.polygons:
    for v in p.vertices: vm[v] = me.materials[p.material_index].name
for side, scut in (('Left', 0.017), ('Right', 0.007)):
    b = arm.data.bones; E = np.array(b[side + 'ForeArm'].head_local); W = np.array(b[side + 'Hand'].head_local)
    ax = (W - E) / np.linalg.norm(W - E); s = (P - W) @ ax; rc = np.linalg.norm((P - W) - np.outer(s, ax), axis=1)
    k = np.where((s > scut + 0.002) & (rc < 0.075) & (s < 0.06))[0]
    c = collections.Counter(); cw = collections.Counter()
    for i in k:
        if vm.get(i) in ('hand_skin', 'hand_nails'): continue
        c[vm.get(i)] += 1
        g = max(me.vertices[i].groups, key=lambda g: g.weight, default=None); cw[vg[g.group] if g else '-'] += 1
    print(side, 'beyond-plane non-hand verts', sum(c.values()), c, cw.most_common(6))
    ii = [i for i in k if vm.get(i) not in ('hand_skin', 'hand_nails')][:5]
    for i in ii: print('   ', i, P[i].round(3), round(float(s[i]), 3), round(float(rc[i]), 3), [(vg[g.group], round(g.weight, 2)) for g in me.vertices[i].groups])
