# Renders of the stationery bugs. CPU preview (no lock):  blender -b --factory-startup --python render_stationery.py -- --mode cpu --what lineup_friend
# Final (one GPU lock hold):  flock /tmp/vibesong-gpu.lock blender -b --factory-startup --python render_stationery.py -- --mode eevee --what all
# what: lineup_friend, lineup_drawer, turntable, dance, close (comma list) or all. Output: ../out/render/
import bpy, os, sys, math, json
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); ST = os.path.dirname(HERE); ROOT = os.path.abspath(os.path.join(ST, '../../../..'))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(k, d): return argv[argv.index(k) + 1] if k in argv else d
MODE = arg('--mode', 'cpu'); WHAT = arg('--what', 'lineup_friend').split(','); RES = arg('--res', '960x540'); TAG = arg('--tag', '')
if 'all' in WHAT: WHAT = ['lineup_friend', 'lineup_drawer', 'turntable', 'dance', 'close']
OUTD = os.path.join(ST, 'out', 'render' + TAG); os.makedirs(OUTD, exist_ok=True)
HDRI = os.path.join(ROOT, 'bakeoff/drawn_dl/hdri/kloofendal_48d_partly_cloudy_puresky.hdr')
def G(x, y, z): return Vector((x, -z, y))

def setup_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; W, H = map(int, RES.split('x')); sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.fps = 24
    if MODE == 'cpu':
        sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(arg('--samples', '24')); sc.cycles.use_denoising = True
        sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 16
    else:
        for e in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
            try: sc.render.engine = e; break
            except Exception: pass
        ee = sc.eevee; ee.taa_render_samples = 48
        for k, v in (('use_shadows', True), ('use_raytracing', True), ('shadow_ray_count', 2), ('use_gtao', True)):
            try: setattr(ee, k, v)
            except Exception: pass
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; nt = w.node_tree
    env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(HDRI)
    bg = nt.nodes['Background']; bg.inputs['Strength'].default_value = 0.6; nt.links.new(env.outputs['Color'], bg.inputs['Color'])
    # cream paper ground with faint ruled lines
    bpy.ops.mesh.primitive_plane_add(size=40); gr = bpy.context.active_object; gr.name = 'paper'
    m = bpy.data.materials.new('paper'); m.use_nodes = True; n = m.node_tree.nodes; b = n['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.92
    tc = n.new('ShaderNodeTexCoord'); sep = n.new('ShaderNodeSeparateXYZ'); m.node_tree.links.new(tc.outputs['Object'], sep.inputs[0])
    wave = n.new('ShaderNodeMath'); wave.operation = 'MULTIPLY'; wave.inputs[1].default_value = 1 / 0.25
    m.node_tree.links.new(sep.outputs['Y'], wave.inputs[0])
    fr = n.new('ShaderNodeMath'); fr.operation = 'FRACT'; m.node_tree.links.new(wave.outputs[0], fr.inputs[0])
    st = n.new('ShaderNodeMath'); st.operation = 'LESS_THAN'; st.inputs[1].default_value = 0.035; m.node_tree.links.new(fr.outputs[0], st.inputs[0])
    mix = n.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs['A'].default_value = (0.62, 0.55, 0.42, 1); mix.inputs['B'].default_value = (0.52, 0.62, 0.78, 1)
    fac = n.new('ShaderNodeMath'); fac.operation = 'MULTIPLY'; fac.inputs[1].default_value = 0.55; m.node_tree.links.new(st.outputs[0], fac.inputs[0])
    m.node_tree.links.new(fac.outputs[0], mix.inputs['Factor']); m.node_tree.links.new(mix.outputs['Result'], b.inputs['Base Color'])
    gr.data.materials.append(m)
    # warm key sun + soft fill
    sd = bpy.data.lights.new('key', 'SUN'); sd.energy = 2.2; sd.color = (1.0, 0.93, 0.82); sd.angle = math.radians(6)
    so = bpy.data.objects.new('key', sd); sc.collection.objects.link(so); so.rotation_euler = Euler((math.radians(52), 0, math.radians(-38)))
    ad = bpy.data.lights.new('rim', 'AREA'); ad.energy = 120; ad.size = 3
    ao = bpy.data.objects.new('rim', ad); sc.collection.objects.link(ao); ao.location = (1.5, 4.0, 3.0)
    ao.rotation_euler = (Vector((0, 0, 0.5)) - ao.location).to_track_quat('-Z', 'Y').to_euler()
    return sc

def import_glb(path, loc=(0, 0, 0), yaw=0.0):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    roots = [o for o in new if o.parent is None]
    for r in roots:
        r.rotation_mode = 'XYZ'; r.location = G(*loc); r.rotation_euler = Euler((0, 0, math.radians(yaw)))
    return new, roots

def camera(sc, eye, look, lens=40):
    cd = bpy.data.cameras.new('cam'); cd.lens = lens; c = bpy.data.objects.new('cam', cd); sc.collection.objects.link(c)
    c.location = G(*eye); c.rotation_euler = (G(*look) - G(*eye)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = c; return c

LINE = [('pin', -1.55, 0), ('clip', -0.80, 0), ('nib', 0.0, 0), ('link', 0.62, -62), ('bulb', 1.75, 0)]
def lineup(state):
    sc = setup_scene(); suf = '' if state == 'friend' else '_drawer'; allroots = []
    for name, x, yaw in LINE:
        _, roots = import_glb(os.path.join(ST, name + suf + '.glb'), (x, 0, 0), yaw); allroots += roots
        if name == 'link':
            yr = math.radians(yaw); back = Vector((-math.sin(yr), 0, -math.cos(yr)))
            for i in range(1, 5):
                fn = 'link_seg_%d.glb' % i if state == 'friend' else 'link_seg_drawer.glb'
                p = Vector((x, 0, 0)) + back * (0.21 * i); import_glb(os.path.join(ST, fn), tuple(p), yaw)
    return sc

def render(sc, path):
    sc.render.filepath = path; bpy.ops.render.render(write_still=True); print('[render]', path)

def do_lineup(state):
    sc = lineup(state)
    camera(sc, (0.0, 0.80, 5.4), (0.1, 0.45, 0), 42); render(sc, os.path.join(OUTD, 'lineup_%s_front.png' % state))
    camera(sc, (-3.4, 1.15, 4.2), (0.15, 0.40, 0), 40); render(sc, os.path.join(OUTD, 'lineup_%s_34.png' % state))

def do_close():
    # close-ups of each bug, befriended + drawer side by side (3/4 from front-left)
    for name, *_ in LINE:
        sc = setup_scene()
        import_glb(os.path.join(ST, name + '.glb'), (-0.55, 0, 0), 0)
        import_glb(os.path.join(ST, name + '_drawer.glb'), (0.55, 0, 0), 0)
        if name == 'link':
            for i in range(1, 3):
                import_glb(os.path.join(ST, 'link_seg_%d.glb' % i), (-0.55, 0, -0.21 * i), 0); import_glb(os.path.join(ST, 'link_seg_drawer.glb'), (0.55, 0, -0.21 * i), 0)
        camera(sc, (-0.9, 1.05, 2.4), (0.0, 0.48, 0), 45); render(sc, os.path.join(OUTD, 'close_%s.png' % name))

def do_turntable():
    sc = lineup('friend'); sc.frame_start, sc.frame_end = 1, 96
    piv = bpy.data.objects.new('piv', None); sc.collection.objects.link(piv)
    c = camera(sc, (0.0, 1.0, 5.6), (0.1, 0.45, 0), 40); c.parent = piv
    piv.rotation_euler = (0, 0, 0); piv.keyframe_insert('rotation_euler', frame=1); piv.rotation_euler = (0, 0, math.radians(360 * 95 / 96))
    piv.keyframe_insert('rotation_euler', frame=96)
    for fc in piv.animation_data.action.fcurves if hasattr(piv.animation_data.action, 'fcurves') else []:
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    sc.render.image_settings.file_format = 'FFMPEG'; sc.render.ffmpeg.format = 'MPEG4'; sc.render.ffmpeg.codec = 'H264'
    sc.render.ffmpeg.constant_rate_factor = 'HIGH'; sc.render.filepath = os.path.join(OUTD, 'turntable_lineup.mp4')
    bpy.ops.render.render(animation=True); print('[render] turntable')

def fcurves_of(act):
    try: return act.fcurves
    except Exception: pass
    out = []
    for L in act.layers:
        for s in L.strips:
            for sl in act.slots: out += list(s.channelbag(sl).fcurves)
    return out

def load_anim_on(name, proxy, clip, loc, mute=True):
    new, roots = import_glb(os.path.join(ST, name + '.glb'), loc, 0)
    arm = [o for o in new if o.type == 'ARMATURE'][0]
    before = set(bpy.data.objects); acts_before = set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, 'bakeoff/act3_cast/anim/dbb_%s_%s.glb' % (proxy, clip)))
    an = [o for o in bpy.data.objects if o not in before]
    act = [a for a in bpy.data.actions if a not in acts_before][0]
    for o in an: bpy.data.objects.remove(o, do_unlink=True)
    if mute:
        for fc in list(fcurves_of(act)):
            if fc.data_path in ('pose.bones["Neck"].rotation_quaternion', 'pose.bones["Head"].rotation_quaternion'):
                try: act.fcurves.remove(fc)
                except Exception: fc.mute = True
    arm.animation_data_create(); arm.animation_data.action = act
    try:
        if arm.animation_data.action_slot is None: arm.animation_data.action_slot = act.slots[0]
    except Exception: pass
    return arm, act

def do_dance():
    # strip: Clip (beetle ab) and Nib (moth ab), Neck/Head muted, 10 frames each. The clips are placed in battle-world coords: shift the
    # armature so the first-frame hips sit at the origin, put the paper at the lowest sole, fixed camera.
    for name, proxy in (('clip', 'beetle'), ('nib', 'moth')):
        sc = setup_scene(); arm, act = load_anim_on(name, proxy, 'ab', (0, 0, 0))
        f0, f1 = act.frame_range; frames = [int(f0 + (f1 - f0) * k / 9) for k in range(10)]
        hs = []; fw = Vector()
        rest_inv = arm.data.bones['Hips'].matrix_local.to_3x3().inverted()
        for f in frames:
            sc.frame_set(f); hs.append(arm.matrix_world @ arm.pose.bones['Hips'].head)
            fw += arm.matrix_world.to_3x3() @ (arm.pose.bones['Hips'].matrix.to_3x3() @ rest_inv) @ Vector((0, -1, 0))
        fw.z = 0; fw = fw.normalized() if fw.length > 1e-6 else Vector((0, -1, 0)); side = Vector((-fw.y, fw.x, 0))
        cx = sum((h.x for h in hs)) / len(hs); cy = sum((h.y for h in hs)) / len(hs)
        arm.location = (-cx, -cy, 0)
        meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.find_armature() is arm]
        dg = bpy.context.evaluated_depsgraph_get(); zmin = 9
        for f in frames:
            sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
            for o in meshes:
                e = o.evaluated_get(dg); me = e.to_mesh(); zmin = min(zmin, min((e.matrix_world @ v.co).z for v in me.vertices)); e.to_mesh_clear()
        bpy.data.objects['paper'].location.z = zmin
        cd = bpy.data.cameras.new('cam'); cd.lens = 38; c = bpy.data.objects.new('cam', cd); sc.collection.objects.link(c); sc.camera = c
        c.location = fw * 2.1 + side * 0.9 + Vector((0, 0, zmin + 0.80)); tgt = Vector((0, 0, zmin + 0.40))
        c.rotation_euler = (tgt - c.location).to_track_quat('-Z', 'Y').to_euler()
        for k, f in enumerate(frames):
            sc.frame_set(f); render(sc, os.path.join(OUTD, 'dance_%s_%02d.png' % (name, k)))

for w in WHAT:
    if w == 'lineup_friend': do_lineup('friend')
    elif w == 'lineup_drawer': do_lineup('drawer')
    elif w == 'close': do_close()
    elif w == 'turntable': do_turntable()
    elif w == 'dance': do_dance()
