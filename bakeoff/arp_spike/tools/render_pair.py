# Side-by-side CPU stills (Cycles, CPU only): two animated character glbs, each turned so its travel points the same way and
# re-centred on its hips per frame; side view (profile: lean / head) + 3/4 front view.
#   blender -b --python render_pair.py -- A.glb B.glb OUTPREFIX F1,F2,F3
import bpy, sys, math, mathutils
argv = sys.argv[sys.argv.index('--') + 1:]
A, Bp, pref, frames = argv[0], argv[1], argv[2], [int(x) for x in argv[3].split(',')]
scn = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
scn.render.fps = 60; scn.render.fps_base = 1.0
figs = []
for path in (A, Bp):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path); new = [o for o in bpy.data.objects if o not in before]
    arm = [o for o in new if o.type == 'ARMATURE'][0]
    act = [a for a in bpy.data.actions if arm.animation_data and arm.animation_data.action == a]
    figs.append(arm)
def hips_world(arm, f):
    scn.frame_set(f); pb = arm.pose.bones['Hips']; return arm.matrix_world @ pb.head
for i, arm in enumerate(figs):
    arm.rotation_mode = 'XYZ'; arm.location = (0, 0, 0); arm.rotation_euler = (math.radians(90) if False else arm.rotation_euler[0], 0, 0)
    base_rot = arm.rotation_euler.copy()
    a0 = hips_world(arm, 0); a1 = hips_world(arm, 239); d = a1 - a0
    arm['yaw'] = math.atan2(-d.x, d.y)   # rotate so travel -> +Y
for f in frames:
    for i, arm in enumerate(figs):
        arm.location = (0, 0, 0); arm.rotation_euler[2] = 0; bpy.context.view_layer.update()
        h = hips_world(arm, f); R = mathutils.Matrix.Rotation(-arm['yaw'], 4, 'Z')
        hr = R @ h; arm.rotation_euler[2] = -arm['yaw']; arm.location = (-hr.x, -hr.y + (-0.55 if i == 0 else 0.55), 0)
    bpy.context.view_layer.update()
    for view in ('side', 'q34'):
        scn.frame_set(f)
        for o in [o for o in bpy.data.objects if o.type in ('CAMERA', 'LIGHT') or o.name == 'floor']: bpy.data.objects.remove(o, do_unlink=True)
        bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, 0)); bpy.context.active_object.name = 'floor'
        cam_d = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cam_d); scn.collection.objects.link(cam); scn.camera = cam
        cam_d.type = 'ORTHO'; cam_d.ortho_scale = 2.4
        if view == 'side': cam.location = (6, 0, 0.85); cam.rotation_euler = (math.radians(90), 0, math.radians(90))
        else: cam.location = (4.2, 4.2, 1.3); cam.rotation_euler = (math.radians(83), 0, math.radians(135))
        sd = bpy.data.lights.new('sun', 'SUN'); sd.energy = 3.0; sun = bpy.data.objects.new('sun', sd); scn.collection.objects.link(sun)
        sun.rotation_euler = (math.radians(40), math.radians(10), math.radians(60))
        scn.world = scn.world or bpy.data.worlds.new('w'); scn.world.use_nodes = True
        scn.world.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.57, 0.6, 1); scn.world.node_tree.nodes['Background'].inputs[1].default_value = 0.8
        scn.render.engine = 'CYCLES'; scn.cycles.device = 'CPU'; scn.cycles.samples = 12; scn.cycles.use_denoising = False
        scn.render.resolution_x = 720; scn.render.resolution_y = 600; scn.render.filepath = f'{pref}_f{f:03d}_{view}.png'
        bpy.ops.render.render(write_still=True); print('RENDERED', scn.render.filepath)
