"""s01_mh_head.py -- blender -b --offline-mode -P s01_mh_head.py -- CFG.json OUT.blend
Builds the CC0 MakeHuman (MPFB2) base head: macro body (age/gender/race from cfg), optional pre-shaping targets (cfg "pre"),
high-poly eyeballs, teeth, tongue. Keeps the original quad topology (eye/mouth edge loops), deletes helper geometry and
everything below cfg neck_cut (m below the head top). Objects: Head, Eyes, Teeth, Tongue (modifiers applied, unparented).
Also stores the MH UV layout and the 'lips'/'joint-*' vertex groups for later steps."""
import bpy, bmesh, os, sys, json, addon_utils
addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
from bl_ext.user_default.mpfb.services import HumanService, TargetService
U = os.path.expanduser('~/.config/blender/4.5/extensions/.user/user_default/mpfb/data')
a = sys.argv[sys.argv.index('--') + 1:]
CFG = json.load(open(a[0])); OUT = a[1]
for _o in list(bpy.data.objects): bpy.data.objects.remove(_o)
mac = TargetService.get_default_macro_info_dict()
m = CFG.get('macro', {})
mac.update(gender=m.get('gender', 0.0), age=m.get('age', 0.42), weight=m.get('weight', 0.45), muscle=m.get('muscle', 0.35),
           proportions=0.5, height=0.5, race=m.get('race', {"asian": 1.0, "caucasian": 0.0, "african": 0.0}))
base = HumanService.create_human(macro_detail_dict=mac, scale=0.1, feet_on_ground=True)
for name, w in CFG.get('pre', {}).items():
    p = TargetService.target_full_path(name)
    if p is None: print('MISSING target', name); continue
    TargetService.load_target(base, p, weight=w, name=name)
TargetService.bake_targets(base)
for typ, f in [('Eyes', 'eyes/high-poly/high-poly.mhclo'), ('Teeth', 'teeth/teeth_base/teeth_base.mhclo'),
               ('Tongue', 'tongue/tongue01/tongue01.mhclo')]:
    HumanService.add_mhclo_asset(os.path.join(U, f), base, asset_type=typ, subdiv_levels=0, material_type='MAKESKIN',
                                 set_up_rigging=False, interpolate_weights=False, import_weights=False)
for o in list(bpy.data.objects):
    if o.type != 'MESH': continue
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    for md in list(o.modifiers):
        with bpy.context.temp_override(object=o, active_object=o):
            bpy.ops.object.modifier_apply(modifier=md.name)
    o.data.transform(o.matrix_world); o.matrix_world.identity()
for o in list(bpy.data.objects):
    if o.type != 'MESH': bpy.data.objects.remove(o)
bm = bmesh.new(); bm.from_mesh(base.data); dl = bm.verts.layers.deform.active
body = base.vertex_groups['body'].index
eobj = [o for o in bpy.data.objects if 'high-poly' in o.name.lower()][0]
eye_z = sum(v.co.z for v in eobj.data.vertices) / len(eobj.data.vertices)
cut = eye_z - CFG.get('neck_cut', 0.20)          # crop height below the eye line (keeps the neck)
print('INFO crop eye_z', eye_z, 'cut', cut, 'zrange', min(v.co.z for v in bm.verts), max(v.co.z for v in bm.verts))
kill = [v for v in bm.verts if (body not in v[dl]) or v.co.z < cut or (v[dl].get(body, 0) < 0.5)]
bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(base.data); bm.free()
base.name = 'Head'; base.data.name = 'Head'
for o in bpy.data.objects:
    n = o.name.lower()
    if 'high-poly' in n: o.name = 'Eyes'
    elif 'teeth' in n: o.name = 'Teeth'
    elif 'tongue' in n: o.name = 'Tongue'
info = {}
for o in bpy.data.objects:
    info[o.name] = dict(v=len(o.data.vertices), f=len(o.data.polygons), dims=[round(x, 4) for x in o.dimensions])
bm = bmesh.new(); bm.from_mesh(base.data)
bnd = [e for e in bm.edges if e.is_boundary]
info['Head']['boundary_edges'] = len(bnd)
info['Head']['quads'] = sum(1 for f in bm.faces if len(f.verts) == 4)
info['Head']['groups'] = [g.name for g in base.vertex_groups][:80]
print('INFO', json.dumps(info))
json.dump(info, open(os.path.splitext(OUT)[0] + '_info.json', 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
