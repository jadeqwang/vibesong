"""Verification renders for the desk set. Imports the exported glbs (so this also proves they re-import).

  preview (Cycles CPU, small, NO GPU lock):
    blender -b --factory-startup --python render_desk.py -- preview eraser|stage
  final (EEVEE 960x540; wrap the whole call in `flock /tmp/vibesong-gpu.lock`):
    blender -b --factory-startup --python render_desk.py -- final all
Outputs in bakeoff/common/desk/out/ (gitignored).
"""
import bpy, math, os, sys
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
REPO = os.path.abspath(os.path.join(ROOT, "..", "..", ".."))
OUT = os.path.join(ROOT, "out")
HDRI = os.path.join(REPO, "bakeoff", "drawn_dl", "hdri", "qwantani_late_afternoon_puresky.hdr")
HUMAN = os.path.join(REPO, "bakeoff", "common", "characters", "charlie.glb")
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["preview", "eraser"]
MODE, WHAT = args[0], args[1]
FINAL = MODE == "final"


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    if FINAL:
        sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
        sc.render.resolution_x, sc.render.resolution_y = 960, 540
        sc.eevee.taa_render_samples = 48
        try:
            sc.eevee.use_raytracing = True
            sc.eevee.use_shadows = True
        except Exception:
            pass
    else:
        sc.render.engine = "CYCLES"
        sc.cycles.device = "CPU"
        sc.cycles.samples = 24
        sc.cycles.use_denoising = True
        sc.render.resolution_x, sc.render.resolution_y = 480, 270
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast" if FINAL else "None"
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(HDRI)
    mp = nt.nodes.new("ShaderNodeMapping")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    mp.inputs["Rotation"].default_value[2] = math.radians(200)
    nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
    nt.links.new(env.outputs["Color"], nt.nodes["Background"].inputs["Color"])
    nt.nodes["Background"].inputs["Strength"].default_value = 1.0
    # cream paper ground
    bpy.ops.mesh.primitive_plane_add(size=400)
    g = bpy.context.object
    m = bpy.data.materials.new("paper_ground")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.86, 0.80, 0.67, 1)
    b.inputs["Roughness"].default_value = 0.95
    g.data.materials.append(m)
    return sc


def import_glb(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    # Godot sorts the face over the grime by material render_priority; EEVEE sorts blended objects by origin,
    # so render the face decals dithered (depth-correct) in these verification renders.
    for m in bpy.data.materials:
        if m.name.startswith("face_"):
            m.surface_render_method = "DITHERED"
    return [o for o in bpy.data.objects if o not in before]


def top_of(objs):
    return [o for o in objs if o.parent is None]


def human(at, facing_deg=0):
    objs = import_glb(HUMAN)
    grey = bpy.data.materials.new("silhouette")
    grey.use_nodes = True
    grey.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.32, 0.32, 0.33, 1)
    grey.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.8
    zs = []
    for o in objs:
        if o.type == "MESH":
            o.data.materials.clear()
            o.data.materials.append(grey)
            for p in o.data.polygons:
                p.material_index = 0
    bpy.context.view_layer.update()
    for o in objs:
        if o.type == "MESH":
            zs += [(o.matrix_world @ v.co).z for v in o.data.vertices]
    h = max(zs) - min(zs)
    for o in top_of(objs):
        o.scale = o.scale * (1.70 / h)
        o.location = at
        o.rotation_euler[2] = math.radians(facing_deg)
    return objs


def cam(loc, look, lens=50):
    c = bpy.data.objects.get("Cam")
    if c is None:
        c = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
        bpy.context.scene.collection.objects.link(c)
        bpy.context.scene.camera = c
    c.data.lens = lens
    c.data.clip_end = 1000
    c.location = loc
    d = Vector(look) - Vector(loc)
    c.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return c


def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("RENDERED", path)


def set_look(objs, grimy):
    for o in objs:
        if o.name.startswith("grime"):
            o.hide_render = not grimy
        if o.name == "face" or o.name.startswith("face."):
            o.hide_render = not grimy
        if o.name.startswith("face_awake"):
            o.hide_render = grimy


def eraser_shots(tag):
    sc = reset()
    er = import_glb(os.path.join(ROOT, "eraser.glb"))
    views = {"front": 0, "q34": 35, "side": 90}
    hum = None
    for grimy in (True, False):
        set_look(er, grimy)
        for vn, ang in views.items():
            a = math.radians(ang)
            # camera orbits around +Z; front is -Y; positive angle swings toward the eraser's left (+X)
            dirv = Vector((math.sin(a), -math.cos(a), 0))
            right = Vector((math.cos(a), math.sin(a), 0))
            if hum:
                for o in top_of(hum):
                    o.location = right * 1.35 + dirv * 0.2
                    o.rotation_euler[2] = a
            else:
                hum = human(right * 1.35 + dirv * 0.2, ang)
            cam(dirv * 6.2 + Vector((0, 0, 1.1)), right * 0.55 + Vector((0, 0, 0.78)), 45)
            render(os.path.join(OUT, f"{tag}_eraser_{'grimy' if grimy else 'clean'}_{vn}.png"))
    # close-up of the grime (raking light from the HDRI) and face
    set_look(er, True)
    for o in top_of(hum):
        o.location = (50, 50, 0)
    cam((0.9, -2.0, 1.25), (0.0, 0, 0.92), 50)
    render(os.path.join(OUT, f"{tag}_eraser_grimy_close.png"))


def turntable():
    sc = reset()
    er = import_glb(os.path.join(ROOT, "eraser.glb"))
    set_look(er, True)
    piv = bpy.data.objects.new("piv", None)
    sc.collection.objects.link(piv)
    for o in top_of(er):
        o.parent = piv
    sc.frame_start, sc.frame_end = 1, 96
    sc.render.fps = 24
    piv.rotation_euler = (0, 0, 0)
    piv.keyframe_insert("rotation_euler", frame=1)
    piv.rotation_euler = (0, 0, math.radians(360))
    piv.keyframe_insert("rotation_euler", frame=97)
    for fc in piv.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"
    cam((0, -4.6, 1.2), (0, 0, 0.7), 45)
    os.makedirs(os.path.join(OUT, "tt"), exist_ok=True)
    sc.render.filepath = os.path.join(OUT, "tt", "f_")
    sc.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(animation=True)
    print("TURNTABLE done")


def stage_shot(tag):
    sc = reset()
    st = import_glb(os.path.join(ROOT, "tape_stage.glb"))
    for o in top_of(st):
        o.location = (0, 0, 1.50)   # stage origin = deck top; lift so the roll's base sits on the ground
    bs = import_glb(os.path.join(ROOT, "book_syntax.glb"))
    for o in top_of(bs):
        o.location = (-15.5, 9.0, 0)
        o.rotation_euler[2] = math.radians(-20)
    bmn = import_glb(os.path.join(ROOT, "book_manual.glb"))
    for o in top_of(bmn):   # leaning against SYNTAX's side
        o.location = (-7.5, 12.5, 0)
        o.rotation_euler = (0, math.radians(-14), math.radians(-35))
    human((0.8, -1.0, 1.50), 10)
    human((4.0, -10.0, 0.0), 0)
    cam((14, -30, 9), (-3, 2, 4), 30)
    render(os.path.join(OUT, f"{tag}_stage_wide.png"))
    cam((6.5, -8.5, 3.2), (0, 0, 1.2), 30)
    render(os.path.join(OUT, f"{tag}_stage_close.png"))
    cam((-2, -14, 3.5), (-12, 9, 7), 35)
    render(os.path.join(OUT, f"{tag}_books.png"))


if WHAT in ("eraser", "all"):
    eraser_shots(MODE)
if WHAT in ("stage", "all"):
    stage_shot(MODE)
if WHAT in ("turntable", "all") and FINAL:
    turntable()
