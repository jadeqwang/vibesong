# CPU-only Blender (no render): export Max aw4w Body (evaluated at rest incl. active shape keys), skin weights, bones, hair verts.
# -> cam/xmc_body_rest.npz (binary, not committed)
import bpy, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='/home/jade/Documents/vibesong/work/max_r1/build/aw4w.glb')
arm = bpy.data.objects['Armature']; arm.data.pose_position = 'REST'
dg = bpy.context.evaluated_depsgraph_get()
def evmesh(name):
    o = bpy.data.objects[name]; oe = o.evaluated_get(dg); me = oe.to_mesh()
    me.calc_loop_triangles()
    M = np.array(o.matrix_world)
    V = np.array([M[:3, :3] @ np.array(v.co) + M[:3, 3] for v in me.vertices])
    F = np.array([t.vertices[:] for t in me.loop_triangles])
    return o, me, V, F
o, me, V, F = evmesh('Body')
names = [b.name for b in arm.data.bones]; idx = {n: i for i, n in enumerate(names)}
gi = {g.index: g.name for g in o.vertex_groups}
W = np.zeros((len(V), 4)); J = np.zeros((len(V), 4), int)
for v in me.vertices:
    gs = sorted([(g.weight, gi[g.group]) for g in v.groups if gi[g.group] in idx], reverse=True)[:4]
    s = sum(w for w, _ in gs) or 1
    for k, (w, n) in enumerate(gs): W[v.index, k] = w / s; J[v.index, k] = idx[n]
AM = np.array(arm.matrix_world)
H = np.array([(AM @ np.append(np.array(b.head_local), 1))[:3] for b in arm.data.bones])
T = np.array([(AM @ np.append(np.array(b.tail_local), 1))[:3] for b in arm.data.bones])
R = np.array([AM @ np.array(b.matrix_local) for b in arm.data.bones])
par = np.array([idx[b.parent.name] if b.parent else -1 for b in arm.data.bones])
_, _, HV, HF = evmesh('JadeHair')
np.savez('/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/cam/xmc_body_rest.npz', V=V, F=F, W=W, J=J, H=H, T=T, R=R, par=par, names=np.array(names), HV=HV, HF=HF)
print('EXPORT ok', V.shape, F.shape, HV.shape, 'Z-up?', V.min(0).round(3), V.max(0).round(3))
