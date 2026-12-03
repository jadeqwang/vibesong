# Blender: posed (action from ACT_GLB) close renders of both arms / thighs, material colours (patch red), for the spike pass.
import bpy, sys, os, mathutils
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a[0]); sc = bpy.context.scene
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.environ['ACT_GLB'])
new = [o for o in bpy.data.objects if o not in before]; a2 = [o for o in new if o.type == 'ARMATURE'][0]
arm.animation_data_create(); arm.animation_data.action = a2.animation_data.action
if hasattr(arm.animation_data, 'action_slot'): arm.animation_data.action_slot = a2.animation_data.action_slot
for o in new: bpy.data.objects.remove(o, do_unlink=True)
mode = os.environ.get('MODE', 'MATERIAL')
for o in bpy.data.objects:
    if o.type == 'MESH':
        for m in o.data.materials: m.diffuse_color = {'patch': (1, 0, 0, 1), 'hand_skin': (0.9, 0.7, 0.5, 1)}.get(m.name, (0.8, 0.8, 0.8, 1))
sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.color_type = mode; sc.display.shading.light = 'STUDIO'
sc.render.resolution_x = sc.render.resolution_y = 480
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = float(a[3]) if len(a) > 3 else 0.45
for f in [int(x) for x in a[2].split(',')]:
    sc.frame_set(f)
    for bn in a[4].split(',') if len(a) > 4 else ('LeftForeArm', 'RightForeArm'):
        pb = arm.pose.bones[bn]; c = arm.matrix_world @ pb.head
        for nm, d in [('f', (0, -1, 0)), ('b', (0, 1, 0)), ('s', (1 if 'Left' in bn else -1, 0, 0.3))]:
            d = mathutils.Vector(d).normalized(); cam.location = c + d * 1.0; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
            sc.render.filepath = f'{a[1]}_f{f}_{bn}_{nm}.png'; bpy.ops.render.render(write_still=True)
