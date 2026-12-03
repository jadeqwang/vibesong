# Blender: close-up renders of one hand of a (possibly animated) glb at given frames, 4 view directions, textured (workbench).
#   blender -b -P hand_render.py -- <glb> <out_prefix> <bone> <frame,frame,...> [size_m] [hide_mesh_substr]
import bpy, sys, math, mathutils
a = sys.argv[sys.argv.index('--') + 1:]; src, outp, bone = a[0], a[1], a[2]; frames = [int(x) for x in a[3].split(',')]
size = float(a[4]) if len(a) > 4 else 0.22
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
sc = bpy.context.scene; arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
import os
if os.environ.get('ACT_GLB'):     # take the animation from another glb with the same skeleton
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.environ['ACT_GLB'])
    new = [o for o in bpy.data.objects if o not in before]; a2 = [o for o in new if o.type == 'ARMATURE'][0]
    arm.animation_data_create(); arm.animation_data.action = a2.animation_data.action
    if hasattr(arm.animation_data, 'action_slot'): arm.animation_data.action_slot = a2.animation_data.action_slot
    for o in new: bpy.data.objects.remove(o, do_unlink=True)
for o in bpy.data.objects:
    if o.type == 'MESH' and len(a) > 5 and a[5] in o.name: o.hide_render = True
sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.color_type = 'TEXTURE'; sc.display.shading.light = 'STUDIO'
sc.display.shading.show_cavity = False; sc.render.resolution_x = sc.render.resolution_y = 512; sc.render.film_transparent = False
sc.world = bpy.data.worlds.new('w'); sc.world.color = (0.8, 0.82, 0.86)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = size; cam.data.clip_start = 0.01
for f in frames:
    sc.frame_set(f); pb = arm.pose.bones[bone]; M = arm.matrix_world @ pb.matrix
    c = M @ mathutils.Vector((0, pb.length * 0.6, 0))
    for nm, d in [('front', (0, -1, 0)), ('side', (1, 0, 0)), ('back', (0, 1, 0)), ('oside', (-1, 0, 0)), ('top', (0, 0, 1))]:
        d = mathutils.Vector(d); cam.location = c + d * 1.0
        cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler() if nm != 'top' else (0, 0, 0)
        sc.render.filepath = f'{outp}_f{f}_{nm}.png'; bpy.ops.render.render(write_still=True)
