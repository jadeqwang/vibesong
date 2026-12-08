# CPU Blender: MPFB FEMALE body WITH ITS OWN Mixamo rig + weights (copy of max_r1 male/xmc_male_rig.py, + faces, UVs, optional
# arm re-pose baked into the rest, optional mhclo clothes fitted by MPFB on the same human).
# usage: blender -b --offline-mode --factory-startup -P jb_rig.py -- OUT.npz '{"macro":{...},"targets":{...},"arm_down":20,"clothes":[mhclo,...]}'
# npz: V F UV(per corner, F.shape+(2,)) W names parents heads (posed rest), + per clothes item: c{i}_V c{i}_F c{i}_UV c{i}_W c{i}_name
import bpy, sys, json, numpy as np, addon_utils, mathutils
addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
from bl_ext.user_default.mpfb.services import HumanService, TargetService
a = sys.argv[sys.argv.index('--') + 1:]; OUT = a[0]; over = json.loads(a[1]) if len(a) > 1 else {}
for _o in list(bpy.data.objects): bpy.data.objects.remove(_o)
mac = TargetService.get_default_macro_info_dict()
mac.update(gender=0.0, age=0.5, muscle=0.5, weight=0.4, proportions=0.5, height=0.5, cupsize=0.5, firmness=0.5,
           race={"asian": 1.0, "caucasian": 0.0, "african": 0.0})
mac.update(over.get('macro', {}))
base = HumanService.create_human(macro_detail_dict=mac, scale=0.1, feet_on_ground=True, mask_helpers=False)
for t, w in over.get('targets', {}).items():
    TargetService.load_target(base, TargetService.target_full_path(t), weight=float(w), name=t)
TargetService.bake_targets(base)
bpy.context.view_layer.update()
arm = HumanService.add_builtin_rig(base, 'mixamo', import_weights=True)
bpy.context.view_layer.update()
CL = []
for f in over.get('clothes', []):
    c = HumanService.add_mhclo_asset(f, base, asset_type="Clothes", subdiv_levels=0, material_type="MAKESKIN")
    CL.append((f, c))
bpy.context.view_layer.update()
# disable every non-armature modifier (delete-group masks, subsurf) so the full body is exported
for o in [base] + [c for _, c in CL]:
    for m in o.modifiers:
        if m.type != 'ARMATURE': m.show_viewport = False; m.show_render = False
# optional re-pose (degrees): arms down about the body's forward axis (Blender -y = front), legs apart
pb = arm.pose.bones
def rot_world(bn, axis, deg):
    b = pb[bn]; M = arm.matrix_world @ b.matrix
    R = mathutils.Matrix.Rotation(np.radians(deg), 4, axis)
    loc = M.to_translation(); Mn = mathutils.Matrix.Translation(loc) @ R @ mathutils.Matrix.Translation(-loc) @ M
    b.matrix = arm.matrix_world.inverted() @ Mn; bpy.context.view_layer.update()
ad = float(over.get('arm_down', 0.0))
if ad:
    rot_world("mixamorig:LeftArm", "Y", ad); rot_world("mixamorig:RightArm", "Y", -ad)
for bn, ax, deg in over.get('rots', []):   # extra world rotations [bone, axis, deg]
    rot_world('mixamorig:' + bn, ax, deg)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
def dump(o, keep=None):
    oe = o.evaluated_get(dg); me = oe.to_mesh(); me.calc_loop_triangles()
    BM = np.array(o.matrix_world)
    V = np.array([v.co[:] for v in me.vertices]); V = V @ BM[:3, :3].T + BM[:3, 3]
    T = np.array([t.vertices[:] for t in me.loop_triangles], int)
    Lp = np.array([t.loops[:] for t in me.loop_triangles], int)
    uvl = me.uv_layers.active
    UV = np.array([d.uv[:] for d in uvl.data]) if uvl else np.zeros((len(me.loops), 2))
    UVc = UV[Lp]
    oe.to_mesh_clear()
    return V, T, UVc
V, F, UVc = dump(base)
bodyg = base.vertex_groups['body'].index
keep = np.array([any(g.group == bodyg for g in v.groups) for v in base.data.vertices])
fk = keep[F].all(1); F = F[fk]; UVc = UVc[fk]
ki = np.flatnonzero(keep); remap = -np.ones(len(keep), int); remap[ki] = np.arange(len(ki)); F = remap[F]; Vb = V[keep]
AM = np.array(arm.matrix_world)
names, heads, parents = [], [], []
for b in arm.pose.bones:
    names.append(b.name.replace('mixamorig:', '')); heads.append((arm.matrix_world @ b.head)[:])
    parents.append(b.parent.name.replace('mixamorig:', '') if b.parent else '')
ni = {n: i for i, n in enumerate(names)}
def weights(o, nv, rows=None):
    gi = {vg.index: vg.name.replace('mixamorig:', '') for vg in o.vertex_groups}
    W = np.zeros((nv, len(names)))
    for v in o.data.vertices:
        r = v.index if rows is None else rows.get(v.index)
        if r is None: continue
        for g in v.groups:
            n = gi.get(g.group)
            if n in ni: W[r, ni[n]] += g.weight
    return W
W = weights(base, len(ki), {int(v): r for r, v in enumerate(ki)})
dz = Vb[:, 2].min()
out = dict(V=Vb - [0, 0, dz], F=F, UV=UVc, W=W, names=np.array(names), parents=np.array(parents), heads=np.array(heads) - [0, 0, dz])
for i, (f, c) in enumerate(CL):
    Vc, Fc, UVcc = dump(c); out[f'c{i}_V'] = Vc - [0, 0, dz]; out[f'c{i}_F'] = Fc; out[f'c{i}_UV'] = UVcc
    out[f'c{i}_W'] = weights(c, len(c.data.vertices)); out[f'c{i}_name'] = np.array(f)
np.savez(OUT, **out)
json.dump(dict(macro=mac, extra_targets=over.get('targets', {}), arm_down=ad, rots=over.get('rots', []), clothes=over.get('clothes', []),
               rig='mpfb standard mixamo', scale=0.1, mpfb='bl_ext.user_default.mpfb (Blender 4.5)'),
          open(OUT.replace('.npz', '_settings.json'), 'w'), indent=1, default=str)
H = out['heads']
print('JBRIG', Vb.shape, 'F', F.shape, 'height', round(float(out['V'][:, 2].max()), 3), 'bones', len(names), 'unweighted', int((W.sum(1) == 0).sum()),
      'Larm', np.round(H[ni['LeftArm']], 3).tolist(), 'Neck', np.round(H[ni['Neck']], 3).tolist(), 'Head', np.round(H[ni['Head']], 3).tolist(),
      'clothes', [(c.name, len(c.data.vertices)) for _, c in CL])
