# Blender: ortho side (from the character's left, +X glTF) and front render of a glb at rest or at animation time t (s),
# with a plumb line through the hip-joint midpoint and the joint chain drawn as an overlay (json of projected joints written too).
#   blender -b --python side_render.py -- in.glb out_prefix [t_seconds|rest] [res]
import bpy, sys, math, mathutils, json
argv = sys.argv[sys.argv.index('--') + 1:]; src, outp = argv[0], argv[1]; T = argv[2] if len(argv) > 2 else 'rest'; RES = int(argv[3]) if len(argv) > 3 else 600
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 60; bpy.ops.import_scene.gltf(filepath=src); sc = bpy.context.scene
for o in list(sc.objects):
    if o.type == 'MESH' and o.name.startswith('hair_hatless'): o.hide_render = True
arm = next(o for o in sc.objects if o.type == 'ARMATURE')
if T == 'rest':
    arm.data.pose_position = 'REST'
else:
    fps = 60; sc.render.fps = fps
    act = bpy.data.actions[0] if bpy.data.actions else None
    sc.frame_set(int(round(float(T) * fps)))
bpy.context.view_layer.update()
sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'TEXTURE'
sc.render.resolution_x = RES; sc.render.resolution_y = int(RES * 1.3); sc.render.film_transparent = False
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.85, 0.85, 0.83, 1)
J = {}
for b in arm.pose.bones: J[b.name] = list(arm.matrix_world @ b.head)
hips = mathutils.Vector(J['Hips']); hipmid = (mathutils.Vector(J['LeftUpLeg']) + mathutils.Vector(J['RightUpLeg'])) / 2
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 1.8 * 1.3 / 1.3 * 1.3
out = {}
for view in ('side', 'front'):
    # Blender: glTF +Z (char forward) = Blender -Y; glTF +X (char left) = Blender +X
    left = mathutils.Vector(J['LeftUpLeg']) - mathutils.Vector(J['RightUpLeg']); left.z = 0; left.normalize(); fwd = left.cross(mathutils.Vector((0, 0, 1)))
    d = left if view == 'side' else fwd
    tgt = mathutils.Vector((hipmid.x, hipmid.y, 0.85)); cam.location = tgt + 5 * d
    cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.view_layer.update()
    from bpy_extras.object_utils import world_to_camera_view
    proj = {k: list(world_to_camera_view(sc, cam, mathutils.Vector(v)))[:2] for k, v in J.items()}
    sc.render.filepath = f'{outp}_{view}.png'; bpy.ops.render.render(write_still=True); out[view] = proj
json.dump({'joints_world': J, 'proj': out, 'res': [sc.render.resolution_x, sc.render.resolution_y]}, open(outp + '_joints.json', 'w'))
