import bpy, sys, mathutils, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0]); sc = bpy.context.scene; arm = bpy.data.objects['Armature']; body = bpy.data.objects['body']
for m in body.data.materials:
    m.diffuse_color = {'patch': (1, 0, 0, 1), 'hand_skin': (0.9, 0.7, 0.5, 1), 'hand_nails': (0, 0, 1, 1)}.get(m.name, (0.8, 0.8, 0.8, 1))
sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.color_type = a[2] if len(a) > 2 else 'MATERIAL'; sc.display.shading.light = 'STUDIO'
sc.render.resolution_x = sc.render.resolution_y = 600
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 0.12
for bn in ('LeftHand', 'RightHand'):
    c = arm.data.bones[bn].head_local.copy()
    for nm, d in [('front', (0, -1, 0)), ('out', (1 if bn[0] == 'L' else -1, 0, 0)), ('back', (0, 1, 0)), ('in', (-1 if bn[0] == 'L' else 1, 0, 0))]:
        d = mathutils.Vector(d); cam.location = c + d * 0.5; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = f'{a[1]}_{bn}_{nm}.png'; bpy.ops.render.render(write_still=True)
