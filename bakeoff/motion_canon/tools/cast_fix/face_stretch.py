# Blender: faces whose area grows most (posed vs rest) over sampled frames of an action from ACT_GLB; report by material / bones.
import bpy, sys, os, numpy as np, collections, json
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a[0])
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.environ['ACT_GLB'])
new = [o for o in bpy.data.objects if o not in before]; a2 = [o for o in new if o.type == 'ARMATURE'][0]
arm.animation_data_create(); arm.animation_data.action = a2.animation_data.action
if hasattr(arm.animation_data, 'action_slot'): arm.animation_data.action_slot = a2.animation_data.action_slot
for o in new: bpy.data.objects.remove(o, do_unlink=True)
mo = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('body')][0]; me = mo.data; vg = {g.index: g.name for g in mo.vertex_groups}
F = [list(p.vertices) for p in me.polygons]; tri = [f[:3] for f in F]; T = np.array(tri)
R0 = np.array([v.co[:] for v in me.vertices])
def areas(P): return 0.5 * np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1)
A0 = areas(R0) + 1e-10; worst = np.zeros(len(T)); grow = np.zeros(len(T))
for f in [int(x) for x in a[1].split(',')]:
    bpy.context.scene.frame_set(f); ev = mo.evaluated_get(bpy.context.evaluated_depsgraph_get()); m2 = ev.to_mesh()
    P = np.array([v.co[:] for v in m2.vertices]); ev.to_mesh_clear(); A = areas(P)
    worst = np.maximum(worst, A / A0); grow = np.maximum(grow, A - A0)
mats = [me.materials[p.material_index].name for p in me.polygons]
def dom(i):
    g = max(me.vertices[i].groups, key=lambda g: g.weight, default=None); return vg[g.group] if g else '-'
big = np.where(grow > float(a[2]))[0]
c = collections.Counter((mats[i], dom(T[i][0])) for i in big)
print('faces growing >', a[2], 'm2:', len(big), c.most_common(15))
json.dump([int(i) for i in big], open(a[3], 'w'))
