import bpy, addon_utils, sys
addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
from bl_ext.user_default.mpfb.services import HumanService, TargetService
bpy.ops.wm.read_factory_settings(use_empty=True)
mac = TargetService.get_default_macro_info_dict()
mac.update(gender=0.0, age=0.5, weight=0.42, muscle=0.45, proportions=0.5, height=0.5, race={"asian": 1.0, "caucasian": 0.0, "african": 0.0})
base = HumanService.create_human(macro_detail_dict=mac, scale=0.1, feet_on_ground=True)
print('VG', [g.name for g in base.vertex_groups])
print('DIM', tuple(base.dimensions), len(base.data.vertices))
print('SIG', HumanService.add_mhclo_asset.__code__.co_varnames[:12])
