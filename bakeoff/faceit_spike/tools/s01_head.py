"""s01_head.py: build a neutral CC0 MakeHuman (MPFB2) head + eyes/teeth/tongue, crop at the neck. -> out/s01_head.blend"""
import bpy, bmesh, os, sys, addon_utils
addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
from bl_ext.user_default.mpfb.services import HumanService, TargetService
U = os.path.expanduser('~/.config/blender/4.5/extensions/.user/user_default/mpfb/data')
OUT = sys.argv[sys.argv.index('--') + 1]
for _o in list(bpy.data.objects): bpy.data.objects.remove(_o)
mac = TargetService.get_default_macro_info_dict()
mac.update(gender=0.0, age=0.45, weight=0.45, muscle=0.4, proportions=0.5, height=0.5, race={"asian": 1.0, "caucasian": 0.0, "african": 0.0})
base = HumanService.create_human(macro_detail_dict=mac, scale=0.1, feet_on_ground=True)
TargetService.bake_targets(base)
for typ, f in [('Eyes', 'eyes/high-poly/high-poly.mhclo'), ('Teeth', 'teeth/teeth_base/teeth_base.mhclo'), ('Tongue', 'tongue/tongue01/tongue01.mhclo')]:
    HumanService.add_mhclo_asset(os.path.join(U, f), base, asset_type=typ, subdiv_levels=0, material_type='MAKESKIN',
                                 set_up_rigging=False, interpolate_weights=False, import_weights=False)
# apply any modifiers on parts, unparent
for o in list(bpy.data.objects):
    if o.type != 'MESH': continue
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    bpy.context.view_layer.objects.active = o
    for m in list(o.modifiers):
        with bpy.context.temp_override(object=o, active_object=o):
            bpy.ops.object.modifier_apply(modifier=m.name)
for o in list(bpy.data.objects):
    if o.type != 'MESH': bpy.data.objects.remove(o)
# base: delete helper geometry, crop below neck
eyez = max(v.co.z for v in base.data.vertices)  # top of head
bm = bmesh.new(); bm.from_mesh(base.data)
dl = bm.verts.layers.deform.active
body = base.vertex_groups['body'].index
neck_z = (base.matrix_world @ base.data.vertices[0].co).z  # placeholder
mw = base.matrix_world
headtop = max((mw @ v.co).z for v in base.data.vertices if any(g.group == body for g in v.groups))
cut = headtop - 0.30   # 30 cm below top of head (keeps neck)
kill = [v for v in bm.verts if body not in v[dl] or (mw @ v.co).z < cut]
bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(base.data); bm.free()
base.name = 'Head'
for o in bpy.data.objects:
    if o.type == 'MESH': print('OBJ', o.name, len(o.data.vertices), tuple(round(x, 3) for x in o.dimensions))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
