# xcc copy of Max agent male/xmc_male_rig.py (Charlie): same builder; Charlie settings passed as the JSON argument.
# CPU Blender: clean MPFB MALE body WITH ITS OWN Mixamo rig + weights (coordinator round 3b: stop squeezing bodies onto
# Jade's r12 skeleton). Exports body verts (glb Body[:13380] order), its MPFB A-pose rest skeleton (head/tail/matrix per
# bone, Mixamo names without the 'mixamorig:' prefix) and the MPFB weights. Settings (macros + extra targets) go to *_settings.json.
# usage: blender -b --offline-mode --factory-startup -P xmc_male_rig.py -- OUT.npz '{"macro":{...},"targets":{"measure-shoulder-dist-incr":0.5}}'
import bpy, sys, json, numpy as np, addon_utils
addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
from bl_ext.user_default.mpfb.services import HumanService, TargetService
a = sys.argv[sys.argv.index('--') + 1:]; OUT = a[0]; over = json.loads(a[1]) if len(a) > 1 else {}
for _o in list(bpy.data.objects): bpy.data.objects.remove(_o)
mac = TargetService.get_default_macro_info_dict()
mac.update(gender=1.0, age=0.5, muscle=0.50, weight=0.36, proportions=0.5, height=0.5, cupsize=0.5, firmness=0.5,
           race={"asian": 1.0, "caucasian": 0.0, "african": 0.0})
mac.update(over.get('macro', {}))
base = HumanService.create_human(macro_detail_dict=mac, scale=0.1, feet_on_ground=True, mask_helpers=False)
for t, w in over.get('targets', {}).items():
    TargetService.load_target(base, TargetService.target_full_path(t), weight=float(w), name=t)
TargetService.bake_targets(base)
bpy.context.view_layer.update()
arm = HumanService.add_builtin_rig(base, 'mixamo', import_weights=True)
bpy.context.view_layer.update()
bodyg = base.vertex_groups['body'].index
keep = np.array([any(g.group == bodyg for g in v.groups) for v in base.data.vertices])
BM = np.array(base.matrix_world); V = np.array([BM[:3, :3] @ np.array(v.co) + BM[:3, 3] for v in base.data.vertices])[keep]
AM = np.array(arm.matrix_world)
names, heads, tails, mats, parents = [], [], [], [], []
for b in arm.data.bones:
    nm = b.name.replace('mixamorig:', ''); names.append(nm)
    heads.append(AM[:3, :3] @ np.array(b.head_local) + AM[:3, 3]); tails.append(AM[:3, :3] @ np.array(b.tail_local) + AM[:3, 3])
    mats.append(AM @ np.array(b.matrix_local)); parents.append(b.parent.name.replace('mixamorig:', '') if b.parent else '')
gi = {vg.index: vg.name.replace('mixamorig:', '') for vg in base.vertex_groups}
W = np.zeros((int(keep.sum()), len(names))); ni = {n: i for i, n in enumerate(names)}
kidx = np.flatnonzero(keep); row = {int(v): r for r, v in enumerate(kidx)}
for v in base.data.vertices:
    if v.index not in row: continue
    for g in v.groups:
        n = gi.get(g.group)
        if n in ni: W[row[v.index], ni[n]] += g.weight
dz = V[:, 2].min(); V[:, 2] -= dz
heads = np.array(heads); tails = np.array(tails); mats = np.array(mats); heads[:, 2] -= dz; tails[:, 2] -= dz; mats[:, 2, 3] -= dz
np.savez(OUT, V=V, names=np.array(names), parents=np.array(parents), heads=heads, tails=tails, mats=mats, W=W,
         keep_is_prefix=np.array(bool(keep[:keep.sum()].all())))
json.dump(dict(macro=mac, extra_targets=over.get('targets', {}), rig='mpfb standard mixamo (weights.mixamo.json)', scale=0.1,
               feet_on_ground=True, body_verts=int(keep.sum()), mpfb='bl_ext.user_default.mpfb (Blender 4.5)'),
          open(OUT.replace('.npz', '_settings.json'), 'w'), indent=1, default=str)
print('MALERIG', V.shape, 'height', round(float(V[:, 2].max()), 3), 'bones', len(names), 'unweighted', int((W.sum(1) == 0).sum()),
      'Larm', np.round(heads[ni['LeftArm']], 3).tolist(), 'Neck', np.round(heads[ni['Neck']], 3).tolist(), 'Head', np.round(heads[ni['Head']], 3).tolist())
