# Build the source hand for hand_graft.py: a MakeHuman (CC0 system assets, via MPFB2 in Blender 4.5) young adult female with the
# game_engine rig (separate fingers), saved as _work/mh_hand/mh_body.blend. No network.
#   blender -b --offline-mode -P mh_hand_src.py
import bpy, os, sys, addon_utils
addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
from bl_ext.user_default.mpfb.services import HumanService, TargetService
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '_work/mh_hand/mh_body.blend')
bpy.ops.wm.read_factory_settings(use_empty=True)
mac = TargetService.get_default_macro_info_dict()
mac.update(gender=0.0, age=0.5, weight=0.42, muscle=0.45, proportions=0.5, height=0.5, race={"asian": 1.0, "caucasian": 0.0, "african": 0.0})
base = HumanService.create_human(macro_detail_dict=mac, scale=0.1, feet_on_ground=False)
TargetService.bake_targets(base)
rig = HumanService.add_builtin_rig(base, "game_engine")
base.name = 'mh_body'; rig.name = 'mh_rig'
print('VG', [g.name for g in base.vertex_groups][:400])
print('BONES', [b.name for b in rig.data.bones])
bpy.ops.wm.save_as_mainfile(filepath=OUT); print('SAVED', OUT)
