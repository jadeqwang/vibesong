# CPU Blender: a clean default MALE MakeHuman body via MPFB2 (no extra targets), body vertices only (same order/indices as
# base.obj body = glb Body[:13380]). Settings are written next to the output (round-3 brief: proper male body for Max).
# usage: blender -b --offline-mode --factory-startup -P xmc_male_body.py -- OUT.npz '{"muscle":0.45,...}'
import bpy, sys, json, numpy as np, addon_utils
addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
from bl_ext.user_default.mpfb.services import HumanService, TargetService
a = sys.argv[sys.argv.index('--') + 1:]; OUT = a[0]; over = json.loads(a[1]) if len(a) > 1 else {}
for _o in list(bpy.data.objects): bpy.data.objects.remove(_o)
mac = TargetService.get_default_macro_info_dict()
mac.update(gender=1.0, age=0.5, muscle=0.45, weight=0.42, proportions=0.5, height=0.5, cupsize=0.5, firmness=0.5,
           race={"asian": 1.0, "caucasian": 0.0, "african": 0.0})
for k, v in over.items(): mac[k] = v
base = HumanService.create_human(macro_detail_dict=mac, scale=0.1, feet_on_ground=True, mask_helpers=False)
TargetService.bake_targets(base)
bodyg = base.vertex_groups['body'].index
keep = np.array([any(g.group == bodyg for g in v.groups) for v in base.data.vertices])
BM = np.array(base.matrix_world); V = np.array([BM[:3, :3] @ np.array(v.co) + BM[:3, 3] for v in base.data.vertices])
V = V[keep]; V[:, 2] -= V[:, 2].min()
first = int(np.flatnonzero(~keep)[0]) if (~keep).any() else len(keep)
np.savez(OUT, V=V, keep_is_prefix=np.array(bool(keep[:keep.sum()].all())))
json.dump(dict(macro={k: v for k, v in mac.items()}, extra_targets=[], scale=0.1, feet_on_ground=True, body_verts=int(keep.sum()),
               body_is_prefix=bool(keep[:keep.sum()].all()), mpfb='bl_ext.user_default.mpfb (Blender 4.5)'), open(OUT.replace('.npz', '_settings.json'), 'w'), indent=1, default=str)
print('MALE', V.shape, 'height', V[:, 2].max(), 'prefix', bool(keep[:keep.sum()].all()))
