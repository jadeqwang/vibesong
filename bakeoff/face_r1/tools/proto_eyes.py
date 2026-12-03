"""proto_eyes.py -- blender -b --offline-mode -P proto_eyes.py -- jade.glb out_prefix [cfg.json]
Route 'in-place upgrade' prototype (CPU Cycles, $0): keeps Jade's approved head mesh, brows and painted lash line; cuts the painted
eye opening (an ellipse inside the lash line), puts a procedural anime eyeball behind each opening (rotates for gaze) and a
skin-coloured upper-lid shell above it that rotates down for a blink (the classic game-eye rig: no texture swap, no shape keys).
Renders neutral front / 3/4 / side, blink, half-blink and a look-left frame. Never writes the character files."""
import bpy, bmesh, sys, json, math, mathutils, os
a = sys.argv[sys.argv.index('--') + 1:]; SRC, OUT = a[0], a[1]
CFG = json.load(open(a[2])) if len(a) > 2 else {}
V = mathutils.Vector
EYES = CFG.get('eyes', {'l': [0.0436, 1.4278], 'r': [-0.0301, 1.4278]})   # x, z of the painted iris centres (albedo render)
HW, HH = CFG.get('half_w', 0.0135), CFG.get('half_h', 0.0068)               # opening ellipse (inside the painted lash line)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=SRC)
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name.startswith('Icosphere'): bpy.data.objects.remove(o)
body = [o for o in bpy.data.objects if o.type == 'MESH'][0]
dg = bpy.context.evaluated_depsgraph_get()
def front_hit(x, z):
    ok, loc, nrm, idx = body.ray_cast(V((x, -1.0, z)), V((0, 1, 0)))
    return loc if ok else None
centres = {}
for sd, (x, z) in EYES.items():
    centres[sd] = front_hit(x, z); print('EYE', sd, tuple(centres[sd]))
# 1. openings: an exact ellipse cut as an alpha mask in the face material (world-space test, front surface only), so the hole edge is
# clean whatever the triangles do. (A production build bakes this mask into the texture alpha / cuts real lid geometry.)
for ms in body.material_slots:
    m = ms.material
    if not m or not m.node_tree or ms.material.name != CFG.get('face_mat', 'Material.001'): continue
    nt = m.node_tree; N = nt.nodes; L = nt.links
    out = [n for n in N if n.type == 'OUTPUT_MATERIAL'][0]; surf = out.inputs['Surface'].links[0].from_socket
    geo = N.new('ShaderNodeNewGeometry'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], sep.inputs[0])
    def mth(op, a_, b_=None):
        n = N.new('ShaderNodeMath'); n.operation = op
        for k, v in enumerate((a_, b_)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[k].default_value = v
            else: L.new(v, n.inputs[k])
        return n.outputs[0]
    hole = None
    for sd, (x, z) in EYES.items():
        e = mth('ADD', mth('POWER', mth('DIVIDE', mth('SUBTRACT', sep.outputs['X'], x), HW), 2),
                mth('POWER', mth('DIVIDE', mth('SUBTRACT', sep.outputs['Z'], z), HH), 2))
        inside = mth('MULTIPLY', mth('LESS_THAN', e, 1.0), mth('LESS_THAN', sep.outputs['Y'], centres[sd].y + 0.008))
        hole = inside if hole is None else mth('MAXIMUM', hole, inside)
    tr = N.new('ShaderNodeBsdfTransparent'); mix = N.new('ShaderNodeMixShader')
    L.new(hole, mix.inputs[0]); L.new(surf, mix.inputs[1]); L.new(tr.outputs[0], mix.inputs[2]); L.new(mix.outputs[0], out.inputs['Surface'])
    print('MASKED', m.name)
# 2. eyeballs: ellipsoid (wide anime eye), procedural iris in object space (front = -Y), oval iris, fixed catch-lights
def eye_mat():
    m = bpy.data.materials.new('fq_eye'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N['Principled BSDF']; b.inputs['Roughness'].default_value = 0.08; b.inputs['Coat Weight'].default_value = 0.6
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
    def math_(op, a_, b_=None):
        n = N.new('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((a_, b_)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    ix = CFG.get('iris_x', 0.62); iz = CFG.get('iris_z', 0.74)    # iris radii in unit-sphere coords (taller than wide)
    r = math_('SQRT', math_('ADD', math_('POWER', math_('DIVIDE', sep.outputs['X'], ix * R), 2), math_('POWER', math_('DIVIDE', sep.outputs['Z'], iz * R), 2)))
    front = math_('LESS_THAN', sep.outputs['Y'], 0.0)
    ramp = N.new('ShaderNodeValToRGB'); L.new(r, ramp.inputs[0]); cr = ramp.color_ramp; cr.interpolation = 'EASE'
    stops = [(0.0, (0.004, 0.003, 0.003)), (0.30, (0.006, 0.004, 0.004)), (0.36, (0.035, 0.018, 0.012)),
             (0.80, (0.10, 0.055, 0.035)), (0.93, (0.02, 0.012, 0.01)), (1.0, (0.02, 0.012, 0.01)), (1.02, (0.85, 0.85, 0.87))]
    cr.elements[0].position, cr.elements[0].color = stops[0][0], (*stops[0][1], 1)
    cr.elements[1].position, cr.elements[1].color = stops[-1][0] if stops[-1][0] <= 1 else 1.0, (*stops[-1][1], 1)
    for pos, col in stops[1:-1]:
        e = cr.elements.new(pos); e.color = (*col, 1)
    # sclera outside the iris (r>1) -> white
    white = math_('GREATER_THAN', r, 1.0)
    mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; L.new(white, mix.inputs['Factor'])
    L.new(ramp.outputs[0], mix.inputs['A']); mix.inputs['B'].default_value = (0.86, 0.86, 0.88, 1)
    back = N.new('ShaderNodeMix'); back.data_type = 'RGBA'; L.new(front, back.inputs['Factor'])
    back.inputs['A'].default_value = (0.86, 0.86, 0.88, 1); L.new(mix.outputs['Result'], back.inputs['B'])
    # catch-lights (in eye space so they turn with the eye, like painted anime highlights)
    def spot(cx, cz, rad):
        d = math_('SQRT', math_('ADD', math_('POWER', math_('SUBTRACT', sep.outputs['X'], cx * R), 2), math_('POWER', math_('SUBTRACT', sep.outputs['Z'], cz * R), 2)))
        return math_('MULTIPLY', math_('LESS_THAN', d, rad * R), front)
    hl = math_('MAXIMUM', spot(-0.22, 0.30, 0.17), spot(0.22, -0.30, 0.08))
    em = N.new('ShaderNodeMix'); em.data_type = 'RGBA'; L.new(hl, em.inputs['Factor'])
    L.new(back.outputs['Result'], em.inputs['A']); em.inputs['B'].default_value = (1, 1, 1, 1)
    L.new(em.outputs['Result'], b.inputs['Base Color'])
    return m
R = CFG.get('eye_r', 0.0105); SX = CFG.get('eye_sx', 1.35)
EM = eye_mat()   # ball radius (z) and horizontal stretch
skin = bpy.data.materials.new('fq_lid'); skin.use_nodes = True
skin.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = tuple(CFG.get('skin_lin', (0.80, 0.62, 0.52))) + (1,)
skin.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.6
# the lid shell lives under the brow skin, so the head shadows it; a little skin-coloured emission stands in for the light the
# real lid would get (a production lid is part of the face mesh and is lit like it)
skin.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = tuple(CFG.get('skin_lin', (0.80, 0.62, 0.52))) + (1,)
skin.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = CFG.get('lid_emit', 0.45)
lash = bpy.data.materials.new('fq_lash'); lash.use_nodes = True
lash.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.01, 0.008, 0.008, 1)
eyes, lids = {}, {}
for sd, c in centres.items():
    piv = V((c.x, c.y + R * CFG.get('depth', 1.0), c.z))     # ball centre behind the surface: front pole ~ at the skin
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=R, location=piv)
    e = bpy.context.active_object; e.name = 'eye_' + sd; e.scale = (SX, 1, 1); e.data.materials.append(EM)
    bpy.ops.object.shade_smooth(); eyes[sd] = e
    # upper lid: a slightly larger shell, upper half only, skin with a dark lash rim; pivot = ball centre (rotate about X)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=R * 1.06, location=(0, 0, 0))
    lid = bpy.context.active_object; lid.name = 'lid_' + sd
    bmL = bmesh.new(); bmL.from_mesh(lid.data)
    bmesh.ops.delete(bmL, geom=[v for v in bmL.verts if v.co.z < -1e-6], context='VERTS'); bmL.to_mesh(lid.data); bmL.free()
    lid.data.materials.append(skin); lid.data.materials.append(lash)
    for p in lid.data.polygons:
        p.material_index = 1 if p.center.z < R * 1.06 * 0.18 else 0
    lid.location = piv; lid.scale = (SX, 1, 1); bpy.ops.object.shade_smooth()
    lid['open_deg'] = CFG.get('lid_open_deg', -75.0)   # rotation about X: negative = rolled up behind the brow skin
    lid.rotation_euler = (math.radians(lid['open_deg']), 0, 0); lids[sd] = lid
# 3. render
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(os.environ.get('SPP', '20'))
sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.render.resolution_x = sc.render.resolution_y = int(os.environ.get('RES', '640'))
sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.55, 0.58, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.6
def light(name, rot, en):
    Lo = bpy.data.objects.new(name, bpy.data.lights.new(name, 'SUN')); Lo.data.energy = en; Lo.rotation_euler = rot; sc.collection.objects.link(Lo)
light('key', (math.radians(60), 0, math.radians(-35)), 3.0); light('rim', (math.radians(60), 0, math.radians(160)), 1.5)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
C = V((0.0067, -0.06, float(os.environ.get('CZ', '1.43')))); cam.data.type = 'ORTHO'; cam.data.ortho_scale = float(os.environ.get('OS', '0.15'))
def shoot(tag, views):
    for v, yaw in views:
        d = V((math.sin(math.radians(yaw)), -math.cos(math.radians(yaw)), 0))
        cam.location = C + d * 3; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = f'{OUT}_{tag}_{v}.png'; bpy.ops.render.render(write_still=True)
def pose(lid_deg=None, look=(0, 0)):
    for sd in eyes:
        lids[sd].rotation_euler = (math.radians(lids[sd]['open_deg'] if lid_deg is None else lid_deg), 0, 0)
        eyes[sd].rotation_euler = (math.radians(look[1]), 0, math.radians(look[0]))
bpy.ops.wm.save_as_mainfile(filepath=OUT + '.blend')
pose(); shoot('neutral', [('front', 0), ('q34', -35), ('side', -90)])
for tag, kw in [('half', dict(lid_deg=CFG.get('half_deg', -25))), ('blink', dict(lid_deg=CFG.get('closed_deg', 20))),
                ('lookL', dict(look=(-22, 0))), ('lookUp', dict(look=(0, 12)))]:
    pose(**kw); shoot(tag, [('front', 0)])
