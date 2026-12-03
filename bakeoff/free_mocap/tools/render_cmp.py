# free_mocap: render ONE panel of a side-by-side motion comparison (Blender 4.5, EEVEE): a retargeted character glb (retarget.py output)
# over a time window, fixed camera framed on the hips' path, grey floor with a 0.5 m grid (foot slide reads), optional props.
#   flock /tmp/vibesong-gpu.lock blender -b --python bakeoff/free_mocap/tools/render_cmp.py -- PANEL.json
# PANEL: {"glb", "out" (frame dir), "t": [a, b] clip seconds (0 = the take's first frame), "fps": 30, "res": [480, 540],
#         "cam": {"yaw": 35 (deg, + = toward the character's left side), "h": 1.05, "lens": 35, "dist": null (auto), "tgt_h": 0.85},
#         "props": [{"kind": "guitar", "glb": strat.glb, "bone": "Spine", "tilt": 25, "off": [dx, dy, dz] (m, character frame: x left,
#                    y up, z forward, from the Hips rest position)},
#                   {"kind": "ball", "pos": [x, y, z] (glTF world, y up), "r": 0.08, "color": [r, g, b]}],
#         "label": "..."}
import bpy, json, sys, os, math
from mathutils import Vector, Matrix

P = json.load(open(sys.argv[sys.argv.index('--') + 1]))
fps = P.get('fps', 30); a, b = P['t']; W, H = P.get('res', [480, 540])
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = fps
bpy.ops.import_scene.gltf(filepath=os.path.abspath(P['glb']))
arm = [o for o in sc.objects if o.type == 'ARMATURE'][0]
act = arm.animation_data.action if arm.animation_data else None
f0 = act.frame_range[0] if act else 0.0
for o in sc.objects:
    if o.type == 'ARMATURE': o.show_in_front = False
# hide runtime-only nodes (e.g. Charlie's hatless hair) like the Godot default does
for o in list(sc.objects):
    if o.type == 'MESH' and ('hair_hatless' in o.name): o.hide_render = True

def gl2bl(p): return Vector((p[0], -p[2], p[1]))

hips = arm.pose.bones.get('Hips'); lu = arm.pose.bones.get('LeftUpLeg'); ru = arm.pose.bones.get('RightUpLeg')
frames = []; t = a
while t <= b + 1e-6: frames.append(t); t += 1.0 / fps
HP = []; FW = Vector((0, 0, 0)); TZ = []
toes = [arm.pose.bones.get(n) for n in ('LeftToeBase', 'RightToeBase', 'LeftFoot', 'RightFoot') if arm.pose.bones.get(n)]
for t in frames[::3]:
    sc.frame_set(int(round(f0 + t * fps))); bpy.context.view_layer.update()
    hp = arm.matrix_world @ hips.head; HP.append(hp.copy()); TZ += [(arm.matrix_world @ tb.head).z for tb in toes]
    L = (arm.matrix_world @ lu.head) - (arm.matrix_world @ ru.head); L.z = 0; F = L.cross(Vector((0, 0, 1))); FW += F.normalized()
FW.z = 0; FW.normalize()
mn = Vector((min(p.x for p in HP), min(p.y for p in HP), 0)); mx = Vector((max(p.x for p in HP), max(p.y for p in HP), 0))
C = P.get('cam', {}); fz = P.get('floor', 'auto'); fz = (sorted(TZ)[max(0, len(TZ) // 50)] - 0.045) if fz == 'auto' else float(fz)
tgt = (mn + mx) * 0.5; tgt.z = fz + C.get('tgt_h', 0.8)
yaw = math.radians(C.get('yaw', 35.0)); d = Matrix.Rotation(yaw, 3, 'Z') @ FW
ext = (mx - mn).length; lens = C.get('lens', 35.0)
vfov = 2 * math.atan(24.0 * (H / W if W < H else 1.0) / 2 / lens) if False else 2 * math.atan(36.0 * H / W / 2 / lens)
dist = C.get('dist') or max(2.4, (1.75 + 0.7 * ext) / (2 * math.tan(vfov / 2)))
cam = bpy.data.cameras.new('c'); cam.lens = lens; cam.sensor_fit = 'HORIZONTAL'; cam.sensor_width = 36.0
co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
co.location = tgt + d * dist + Vector((0, 0, fz + C.get('h', 1.0) - tgt.z))
co.rotation_euler = (tgt - co.location).to_track_quat('-Z', 'Y').to_euler()
# floor + grid
bpy.ops.mesh.primitive_plane_add(size=40, location=(tgt.x, tgt.y, fz)); fl = bpy.context.object
m = bpy.data.materials.new('floor'); m.use_nodes = True; nt = m.node_tree; bsdf = nt.nodes['Principled BSDF']
br = nt.nodes.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 40 / 0.5 * 0.5; br.inputs['Mortar Size'].default_value = 0.01
br.inputs['Color1'].default_value = (0.42, 0.44, 0.47, 1); br.inputs['Color2'].default_value = (0.40, 0.42, 0.45, 1); br.inputs['Mortar'].default_value = (0.22, 0.23, 0.26, 1)
br.offset = 0.0; br.squash = 1.0
tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['UV'], br.inputs['Vector']); nt.links.new(br.outputs['Color'], bsdf.inputs['Base Color'])
bsdf.inputs['Roughness'].default_value = 0.9; fl.data.materials.append(m)
# lights + world
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.0; sun.angle = math.radians(8); so = bpy.data.objects.new('sun', sun); sc.collection.objects.link(so)
so.rotation_euler = (math.radians(50), 0, math.atan2(d.x, -d.y) + math.radians(40))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.62, 0.66, 0.72, 1)
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.9
# props
for pr in P.get('props', []):
    if pr['kind'] == 'guitar':
        before = set(sc.objects); bpy.ops.import_scene.gltf(filepath=os.path.abspath(pr['glb'])); new = [o for o in sc.objects if o not in before]
        root = [o for o in new if o.parent is None and o.type == 'MESH'] or [o for o in new if o.parent is None]
        sc.frame_set(int(round(f0))); arm.data.pose_position = 'REST'; bpy.context.view_layer.update()
        hp = arm.matrix_world @ hips.head; off = pr.get('off', [-0.03, 0.10, 0.17])
        # character frame at rest: x left = +X, forward = -Y, up = +Z (Blender)
        loc = hp + Vector((off[0], -off[2], off[1]))
        bone = arm.pose.bones[pr.get('bone', 'Spine')]; bm = arm.matrix_world @ bone.matrix
        for o in root:
            o.matrix_world = Matrix.Translation(loc) @ Matrix.Rotation(math.radians(-pr.get('tilt', 25)), 4, 'Y')
            mw = o.matrix_world.copy(); o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = bone.name
            bpy.context.view_layer.update(); o.matrix_world = mw
        arm.data.pose_position = 'POSE'
    elif pr['kind'] == 'ball':
        bpy.ops.mesh.primitive_uv_sphere_add(radius=pr.get('r', 0.08), location=gl2bl(pr['pos'])); o = bpy.context.object
        mm = bpy.data.materials.new('ball'); mm.diffuse_color = (*pr.get('color', [0.9, 0.6, 0.1]), 1)
        mm.use_nodes = True; mm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*pr.get('color', [0.9, 0.6, 0.1]), 1); o.data.materials.append(mm)
sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = 16
sc.render.resolution_x = W; sc.render.resolution_y = H; sc.render.resolution_percentage = 100
sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90
out = os.path.abspath(P['out']); os.makedirs(out, exist_ok=True)
for i, t in enumerate(frames):
    sc.frame_set(int(round(f0 + t * fps))); sc.render.filepath = f'{out}/f{i:04d}.jpg'; bpy.ops.render.render(write_still=True)
print('RENDER_CMP', P['glb'], len(frames), 'frames ->', out, 'dist', round(dist, 2))
