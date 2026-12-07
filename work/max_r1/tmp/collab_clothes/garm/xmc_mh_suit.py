# CPU Blender: MakeHuman male (Max's cfg_b macros, as r13/build_base) + MPFB system asset male_casualsuit03 (CC0) fitted by MPFB.
# Writes garm/xmc_suit_mh.npz: body verts (body-only, same order as mh_b/fitted Body), body tris, suit verts/faces/uv + per-face material.
import bpy, os, sys, json, numpy as np, addon_utils
addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
from bl_ext.user_default.mpfb.services import HumanService, TargetService
U = os.path.expanduser('~/.config/blender/4.5/extensions/.user/user_default/mpfb/data')
CFG = json.load(open('/home/jade/Documents/vibesong/work/max_r1/r13/base/cfg_b.json'))
ASSET = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else os.path.join(U, 'clothes/male_casualsuit03/male_casualsuit03.mhclo')
OUT = sys.argv[sys.argv.index('--') + 2] if '--' in sys.argv else '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/garm/xmc_suit_mh.npz'
for _o in list(bpy.data.objects): bpy.data.objects.remove(_o)
mac = TargetService.get_default_macro_info_dict(); m = CFG.get('macro', {})
mac.update(gender=m.get('gender', 0.0), age=m.get('age', 0.45), weight=m.get('weight', 0.4), muscle=m.get('muscle', 0.4),
           proportions=m.get('proportions', 0.5), height=m.get('height', 0.45), cupsize=m.get('cupsize', 0.35), firmness=0.5,
           race=m.get('race', {"asian": 1.0, "caucasian": 0.0, "african": 0.0}))
base = HumanService.create_human(macro_detail_dict=mac, scale=0.1, feet_on_ground=True, mask_helpers=False)
for name, w in CFG.get('pre', {}).items():
    p = TargetService.target_full_path(name)
    if p: TargetService.load_target(base, p, weight=w, name=name)
TargetService.bake_targets(base)
bodyg = base.vertex_groups['body'].index
zmin = min(v.co.z for v in base.data.vertices if any(g.group == bodyg for g in v.groups))
for v in base.data.vertices: v.co.z -= zmin
before = set(bpy.data.objects)
HumanService.add_mhclo_asset(ASSET, base, asset_type='Clothes', subdiv_levels=0,
                             material_type='MAKESKIN', set_up_rigging=False, interpolate_weights=False, import_weights=False)
suit = [x for x in bpy.data.objects if x not in before][0]
dg = bpy.context.evaluated_depsgraph_get()
se = suit.evaluated_get(dg).to_mesh(); M = np.array(suit.matrix_world)
SV = np.array([M[:3, :3] @ np.array(v.co) + M[:3, 3] for v in se.vertices])
SF = [list(p.vertices) for p in se.polygons]; SM = np.array([p.material_index for p in se.polygons])
uvl = se.uv_layers.active.data; SUV = [[list(uvl[li].uv) for li in p.loop_indices] for p in se.polygons]
keep = np.array([any(g.group == bodyg for g in v.groups) for v in base.data.vertices])
BM = np.array(base.matrix_world); BV = np.array([BM[:3, :3] @ np.array(v.co) + BM[:3, 3] for v in base.data.vertices])
base.data.calc_loop_triangles(); BT = np.array([t.vertices[:] for t in base.data.loop_triangles])
BT = BT[keep[BT].all(1)]; remap = -np.ones(len(keep), int); remap[keep] = np.arange(keep.sum()); BT = remap[BT]
np.savez(OUT, BV=BV[keep], BT=BT, SV=SV, SM=SM, SF=np.array(SF, dtype=object), SUV=np.array(SUV, dtype=object),
         mats=np.array([m_.name for m_ in suit.data.materials]))
print('SUIT', len(SV), 'faces', len(SF), 'mats', [m_.name for m_ in suit.data.materials], 'body', keep.sum(), 'zrange', SV[:, 2].min(), SV[:, 2].max())
