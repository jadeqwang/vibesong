# Blender: import an animated glb (retarget output), scan frames for skin stretch (edge length ratio vs rest); report worst verts + bones.
#   blender -b -P stretch_scan.py -- <anim.glb> <out.json> [step]
import bpy, sys, json, numpy as np, bmesh
a = sys.argv[sys.argv.index('--') + 1:]; src, out = a[0], a[1]; step = int(a[2]) if len(a) > 2 else 10
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]; meshes = [o for o in bpy.data.objects if o.type == 'MESH']
act = arm.animation_data.action if arm.animation_data else None
f0, f1 = (int(act.frame_range[0]), int(act.frame_range[1])) if act else (0, 0)
res = {}
for mo in meshes:
    me = mo.data; vg = [g.name for g in mo.vertex_groups]
    E = np.array([e.vertices[:] for e in me.edges]); nv = len(me.vertices)
    bpy.context.scene.frame_set(f0)
    # rest = undeformed
    R = np.array([v.co[:] for v in me.vertices]); L0 = np.linalg.norm(R[E[:, 0]] - R[E[:, 1]], axis=1) + 1e-6
    worst = np.zeros(nv); worstf = np.zeros(nv, int)
    dg = bpy.context.evaluated_depsgraph_get()
    for f in range(f0, f1 + 1, step):
        bpy.context.scene.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); ev = mo.evaluated_get(dg); m2 = ev.to_mesh()
        P = np.array([v.co[:] for v in m2.vertices]); ev.to_mesh_clear()
        r = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1) / L0
        rv = np.zeros(nv); np.maximum.at(rv, E[:, 0], r); np.maximum.at(rv, E[:, 1], r)
        upd = rv > worst; worst[upd] = rv[upd]; worstf[upd] = f
    idx = np.argsort(-worst)[:400]
    def bones(i):
        return sorted([(vg[g.group], round(g.weight, 3)) for g in me.vertices[i].groups if g.weight > 0.01], key=lambda x: -x[1])
    mats = [me.materials[p.material_index].name if me.materials else '' for p in me.polygons]
    vmat = {}
    for p in me.polygons:
        for v in p.vertices: vmat.setdefault(v, mats[p.index])
    res[mo.name] = {'n_over2': int((worst > 2).sum()), 'n_over3': int((worst > 3).sum()), 'n_over5': int((worst > 5).sum()),
                    'top': [{'v': int(i), 'ratio': round(float(worst[i]), 2), 'frame': int(worstf[i]), 'rest': [round(x, 4) for x in R[i]],
                             'mat': vmat.get(int(i)), 'bones': bones(int(i))} for i in idx]}
json.dump(res, open(out, 'w'), indent=1)
for k, v in res.items(): print(k, v['n_over2'], v['n_over3'], v['n_over5'])
