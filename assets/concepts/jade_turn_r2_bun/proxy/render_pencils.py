"""Blender: shaded pencil-only renders (transparent film) from the proxy, for pre-placing the pencils in each view before the paint pass.
The head and the bun ellipsoid are holdouts (they hide the pencil parts behind/inside them). 3/4 views: no head holdout (bun-shifted, see proxy.json).
usage: blender -b --factory-startup -P render_pencils.py [-- VIEW...]  -> guides/VIEW_pencils.png (RGBA)"""
import bpy, json, sys, os, math
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = "/home/jade/Documents/vibesong"
sys.path.insert(0, HERE); import cams
J = json.load(open(HERE + "/proxy.json"))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=ROOT + "/work/jade_r15/build/r34x1.glb")
for o in list(bpy.data.objects):
    if o.type == "MESH" and o.name != "Body": bpy.data.objects.remove(o)
    elif o.type not in ("MESH", "ARMATURE", "EMPTY"): bpy.data.objects.remove(o)
head = bpy.data.objects["Body"]; head.is_holdout = True
HAIR_SHELL = 0.033   # r2's painted hair stands ~3.3 cm off the r34x1 skull on top (74-90 px at 0.42 mm/px): the head occluder = skull + this shell
for o in bpy.data.objects:
    if o.type == "MESH" and o.name == "Body":
        dm = o.modifiers.new("hair_shell", "DISPLACE"); dm.strength = HAIR_SHELL; dm.mid_level = 0.0
def gl2bl(p): return Vector((p[0], -p[2], p[1]))
srgb = lambda c: tuple(((x / 255) ** 2.2) for x in c)
def mat(name, rgb, metal=0.0, rough=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*srgb(rgb), 1); b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough; return m
M = {"shaft": mat("shaft", (240, 175, 50), 0, 0.45), "ferrule": mat("ferrule", (200, 200, 205), 1.0, 0.3), "pink": mat("pink", (240, 125, 125), 0, 0.8),
     "blue": mat("blue", (110, 165, 235), 0, 0.8), "wood": mat("wood", (230, 200, 160), 0, 0.8), "graphite": mat("graphite", (60, 60, 65), 0.3, 0.4),
     "rainbow": mat("rainbow", (200, 80, 200), 0, 0.5)}
B = J["bun"]; bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1, location=gl2bl(B["centre"]))
bun = bpy.context.object; r = B["radii_xyz"]; bun.scale = (r[0] * 0.97, r[2] * 0.97, r[1] * 0.97); bun.is_holdout = True
R = J["pencil_radius"] * 1.5   # drawn width: the approved v2 front/back paint the pencils ~1.5x real thickness (~28 px)
def seg(a, b, r1, r2, m, verts=6):
    a, b = gl2bl(a), gl2bl(b); d = b - a
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=d.length, location=(a + b) / 2)
    o = bpy.context.object; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    o.data.materials.append(M[m]); return o
for k, p in J["pencils"].items():
    cap, tip, dr = Vector(p["cap"]), Vector(p["tip"]), Vector(p["dir"])
    seg(tip, tip + dr * 0.006, 0.0002, R * 0.3, "graphite" if k == "pink" else "rainbow", 12)
    seg(tip + dr * 0.006, tip + dr * 0.022, R * 0.3, R * 0.95, "wood", 12)
    seg(tip + dr * 0.022, cap - dr * 0.019, R, R, "shaft", 6)
    seg(cap - dr * 0.019, cap - dr * 0.008, R * 1.02, R * 1.02, "ferrule", 16)
    seg(cap - dr * 0.008, cap, R * 0.97, R * 0.9, k, 16)
sc.render.engine = "BLENDER_EEVEE_NEXT"; sc.render.resolution_x, sc.render.resolution_y = 1024, 1280
sc.render.film_transparent = True; sc.render.image_settings.color_mode = "RGBA"; sc.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.55, 0.55, 1)
ld = bpy.data.lights.new("k", "SUN"); ld.energy = 2.5; lo = bpy.data.objects.new("k", ld); sc.collection.objects.link(lo)
cd = bpy.data.cameras.new("c"); cd.type = "ORTHO"; co = bpy.data.objects.new("c", cd); sc.collection.objects.link(co); sc.camera = co
views = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else list(J["views"])
for v in views:
    c = cams.cam(v); k = c.res / c.S * c.s
    x, y, z = [Vector(gl2bl(a)) for a in (c.x, c.y, c.z)]
    co.matrix_world = Matrix((list(x) + [0], list(y) + [0], list(z) + [0], [0, 0, 0, 1])).transposed(); co.matrix_world.translation = gl2bl(c.t) + z * 3.0
    cd.ortho_scale = 1280 / k; cd.shift_x = -(c.dx) / 1280; cd.shift_y = (768 + c.dy - 640) / 1280
    lo.rotation_euler = (z + y * 0.8 + x * 0.3).to_track_quat("Z", "Y").to_euler()   # soft frontal key from upper camera side
    head.hide_render = v in J.get("view_shift_px", {})
    sc.render.filepath = f"{HERE}/guides/{v}_pencils.png"; bpy.ops.render.render(write_still=True)
