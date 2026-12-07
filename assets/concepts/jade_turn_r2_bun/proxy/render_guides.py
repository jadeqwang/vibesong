"""Blender (4.5) guide renders of the bun proxy at the exact framing of each bun image (padded 1024x1280 frame).
usage: blender -b -P render_guides.py   (reads proxy.json + cams via shots json; writes guides/VIEW_guide.png)
Colours (flat, emission): background light grey, head (skin + hair dome of r34x1) mid grey, bun dark grey,
pink-eraser pencil shaft ORANGE-YELLOW with a PINK cap, blue-eraser pencil shaft YELLOW-GREEN with a BLUE cap, tips dark grey."""
import bpy, bmesh, json, math, sys, os
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = "/home/jade/Documents/vibesong"
sys.path.insert(0, HERE); import cams
J = json.load(open(HERE + "/proxy.json"))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=ROOT + "/work/jade_r15/build/r34x1.glb")
def gl2bl(p): return Vector((p[0], -p[2], p[1]))       # glTF (+y up, +z fwd) -> Blender (+z up, -y fwd)
def mat(name, rgb):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*rgb, 1); o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(e.outputs[0], o.inputs[0]); return m
srgb = lambda c: tuple(((x / 255) ** 2.2) for x in c)
M = {k: mat(k, srgb(c)) for k, c in {"head": (150, 150, 150), "bun": (45, 45, 45), "pink_shaft": (240, 160, 40), "blue_shaft": (200, 220, 40),
     "pink_cap": (255, 110, 150), "blue_cap": (50, 130, 255), "tip": (80, 80, 80)}.items()}
keep = {"Body"}   # skull only: the bun style sweeps the hair back tight; the r34x1 bob dome would read too big
for o in list(bpy.data.objects):
    if o.type == "MESH":
        if o.data.name not in keep and o.name not in keep: bpy.data.objects.remove(o); continue
        o.modifiers.clear() if False else None
        o.data.materials.clear(); o.data.materials.append(M["head"])
        if "Hair" in o.name or "Hair" in o.data.name:   # keep only the dome (the bun style sweeps the long hair up)
            bm = bmesh.new(); bm.from_mesh(o.data); mw = o.matrix_world
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if (mw @ v.co).z < 1.43], context="VERTS"); bm.to_mesh(o.data); bm.free()
    elif o.type not in ("ARMATURE", "EMPTY"): bpy.data.objects.remove(o)
HAIR_SHELL = 0.033   # r2's painted hair stands ~3.3 cm off the r34x1 skull on top (74-90 px at 0.42 mm/px): the head occluder = skull + this shell
for o in bpy.data.objects:
    if o.type == "MESH" and o.name == "Body":
        dm = o.modifiers.new("hair_shell", "DISPLACE"); dm.strength = HAIR_SHELL; dm.mid_level = 0.0
# bun
B = J["bun"]; bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1, location=gl2bl(B["centre"]))
bun = bpy.context.object; r = B["radii_xyz"]; bun.scale = (r[0], r[2], r[1]); bun.data.materials.append(M["bun"])
def cyl(a, b, rad, m):
    a, b = gl2bl(a), gl2bl(b); d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=rad, depth=d.length, location=(a + b) / 2)
    o = bpy.context.object; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    o.data.materials.append(M[m]); OBJ.append(o)
R = J["pencil_radius"]
OBJ = [bun]
for k, p in J["pencils"].items():
    cap, tip, dr = Vector(p["cap"]), Vector(p["tip"]), Vector(p["dir"])
    cyl(tip, tip + dr * 0.018, R * 0.6, "tip"); cyl(tip + dr * 0.018, cap - dr * 0.014, R, k + "_shaft"); cyl(cap - dr * 0.014, cap, R * 1.05, k + "_cap")
# render setup
sc.render.engine = "BLENDER_WORKBENCH" if False else "BLENDER_EEVEE_NEXT"
sc.render.resolution_x, sc.render.resolution_y = 1024, 1280; sc.render.film_transparent = False
sc.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (*srgb((214, 214, 214)), 1)
cd = bpy.data.cameras.new("c"); cd.type = "ORTHO"; co = bpy.data.objects.new("c", cd); sc.collection.objects.link(co); sc.camera = co
views = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["head_front", "head_high_front", "head_q34_l", "head_q34_r", "head_profile_l", "head_profile_r", "head_back"]
for v in views:
    c = cams.cam(v); k = c.res / c.S * c.s
    x, y, z = [Vector(gl2bl(a)) for a in (c.x, c.y, c.z)]
    # gl2bl on direction vectors is the same linear map
    co.matrix_world = Matrix((list(x) + [0], list(y) + [0], list(z) + [0], [0, 0, 0, 1])).transposed()
    co.matrix_world.translation = gl2bl(c.t) + z * 3.0
    cd.ortho_scale = 1280 / k                                   # metres across the larger (1280 px) side
    # principal point: target at (512+dx, 768+dy) px; Blender shift in units of the larger side
    cd.shift_x = -(c.dx) / 1280; cd.shift_y = (768 + c.dy - 640) / 1280
    shifted = v in J.get("view_shift_px", {})
    heads = [o for o in sc.objects if o.type == "MESH" and o not in OBJ]
    # pass 1: head only (opaque background)
    for o in OBJ: o.hide_render = True
    sc.render.film_transparent = False; sc.render.filepath = f"{HERE}/guides/_{v}_head.png"; bpy.ops.render.render(write_still=True)
    # pass 2: bun + pencils on transparent film; the head occludes them (holdout) unless the view is bun-shifted
    for o in OBJ: o.hide_render = False
    for o in heads: o.hide_render = shifted; o.is_holdout = True
    sc.render.film_transparent = True; sc.render.image_settings.color_mode = "RGBA"
    sc.render.filepath = f"{HERE}/guides/_{v}_obj.png"; bpy.ops.render.render(write_still=True)
    for o in heads: o.hide_render = False; o.is_holdout = False
    sc.render.image_settings.color_mode = "RGB"
