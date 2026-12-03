# Blender: list verts whose skin weights mix arm-chain (Arm/ForeArm/Hand/fingers) bones with non-arm bones, or hand/finger verts with
# leg/hip weight; and absolute edge stretch (metres) per frame near the hands.  blender -b -P hand_mix.py -- <glb> <out.json> [step]
import bpy, sys, json, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]; src, out = a[0], a[1]; step = int(a[2]) if len(a) > 2 else 6
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
mo = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('body')][0]; me = mo.data; vg = [g.name for g in mo.vertex_groups]
def side_chain(n):
    for s in ('Left', 'Right'):
        if n.startswith(s + 'Hand') or n in (s + 'ForeArm', s + 'Arm'): return s
    return None
res = {'mixed': []}
for v in me.vertices:
    ws = [(vg[g.group], g.weight) for g in v.groups if g.weight > 0.005]
    ch = [(n, w) for n, w in ws if side_chain(n)]; oth = [(n, w) for n, w in ws if not side_chain(n) and 'Shoulder' not in n and 'Spine' not in n]
    hand = sum(w for n, w in ch if 'Hand' in n)
    if hand > 0.01 and oth: res['mixed'].append({'v': v.index, 'co': [round(c, 4) for c in v.co], 'w': [(n, round(w, 3)) for n, w in ws]})
print('hand+non-arm mixed verts', len(res['mixed']))
E = np.array([e.vertices[:] for e in me.edges]); R = np.array([v.co[:] for v in me.vertices]); L0 = np.linalg.norm(R[E[:, 0]] - R[E[:, 1]], axis=1)
act = arm.animation_data.action if arm.animation_data else None
if act:
    f0, f1 = int(act.frame_range[0]), int(act.frame_range[1]); worst = np.zeros(len(E)); wf = np.zeros(len(E), int)
    for f in range(f0, f1 + 1, step):
        bpy.context.scene.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); ev = mo.evaluated_get(dg); m2 = ev.to_mesh()
        P = np.array([v.co[:] for v in m2.vertices]); ev.to_mesh_clear()
        d = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1) - L0; u = d > worst; worst[u] = d[u]; wf[u] = f
    idx = np.argsort(-worst)[:300]
    def bn(i): return sorted([(vg[g.group], round(g.weight, 3)) for g in me.vertices[i].groups if g.weight > 0.01], key=lambda x: -x[1])
    res['edges'] = [{'e': [int(x) for x in E[i]], 'grow_cm': round(float(worst[i]) * 100, 2), 'frame': int(wf[i]), 'co0': [round(c, 4) for c in R[E[i, 0]]],
                     'b0': bn(E[i, 0]), 'b1': bn(E[i, 1])} for i in idx]
    print('edges growing >2cm', int((worst > 0.02).sum()), '>5cm', int((worst > 0.05).sum()))
json.dump(res, open(out, 'w'), indent=1)
