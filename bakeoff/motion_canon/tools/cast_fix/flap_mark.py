import bpy, sys, numpy as np, mathutils
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0]); arm = bpy.data.objects['Armature']; body = bpy.data.objects['body']; me = body.data
P = np.array([v.co[:] for v in me.vertices]); vg = {g.index: g.name for g in body.vertex_groups}
mk = bpy.data.materials.new('MARK'); mk.diffuse_color = (0, 1, 0, 1); me.materials.append(mk); im = len(me.materials) - 1
legv = np.zeros(len(P), bool)
for v in me.vertices:
    for g in v.groups:
        if 'UpLeg' in vg[g.group] and g.weight > 0.5: legv[v.index] = True
for side, scut in (('Left', 0.017), ('Right', 0.007)):
    b = arm.data.bones; E = np.array(b[side + 'ForeArm'].head_local); W = np.array(b[side + 'Hand'].head_local)
    ax = (W - E) / np.linalg.norm(W - E); s = (P - W) @ ax; rc = np.linalg.norm((P - W) - np.outer(s, ax), axis=1)
    k = legv & (s > scut - 0.03) & (rc < 0.075) & (s < 0.08)
    for p in me.polygons:
        if k[list(p.vertices)].all() and me.materials[p.material_index].name != 'navy': p.material_index = im if p.material_index != me.materials.find('patch') else p.material_index
bpy.ops.wm.save_as_mainfile(filepath=a[1])
