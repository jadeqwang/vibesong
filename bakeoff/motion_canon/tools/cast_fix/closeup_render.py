# Blender: close ortho render of a glb region (rest or anim time t), from a view direction, with an optional marker list.
#   blender -b --python closeup_render.py -- in.glb out.png t|rest cx,cy,cz(glTF) half_size view(front|left|right|q34l|q34r) [marks.json]
# marks.json: [[x,y,z], ...] glTF rest/world points drawn as small red spheres.
import bpy, sys, math, mathutils, json
a = sys.argv[sys.argv.index('--') + 1:]; src, outp, T = a[0], a[1], a[2]; c = [float(x) for x in a[3].split(',')]; hs = float(a[4]); view = a[5]
marks = json.load(open(a[6])) if len(a) > 6 else []
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 60; bpy.ops.import_scene.gltf(filepath=src)
for o in list(sc.objects):
    if o.type == 'MESH' and o.name.startswith('hair_hatless'): o.hide_render = True
arm = next(o for o in sc.objects if o.type == 'ARMATURE')
if T == 'rest': arm.data.pose_position = 'REST'
else: sc.frame_set(int(round(float(T) * 60)))
g2b = lambda p: mathutils.Vector((p[0], -p[2], p[1]))
for i, m in enumerate(marks):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.006, location=g2b(m)); s = bpy.context.object
    mat = bpy.data.materials.new('m%d' % i); mat.diffuse_color = (1, 0, 0, 1); s.data.materials.append(mat)
sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'TEXTURE'
sc.render.resolution_x = 700; sc.render.resolution_y = 700
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2 * hs
D = {'front': (0, 0, 1), 'left': (1, 0, 0), 'right': (-1, 0, 0), 'q34l': (0.7, 0, 0.7), 'q34r': (-0.7, 0, 0.7), 'top': (0.001, 1, 0.3)}[view]
tgt = g2b(c); cam.location = tgt + 3 * g2b(D).normalized(); cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
cam.data.clip_end = 10; sc.render.filepath = outp; bpy.ops.render.render(write_still=True)
