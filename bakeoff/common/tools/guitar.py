"""Build real-size guitar props (Blender, headless) -> bakeoff/common/props/{strat,acoustic}.glb
usage: blender -b --python guitar.py -- <out_dir>
Prop frame (glTF): origin = body centre at the string plane's base (mid-thickness of the body), neck along +X (headstock at +X),
top/strings face +Z, bass side (the side that is UP when played by a right-handed player) = +Y. Units metres.
Empties (identity rotation, i.e. axes = prop axes): grip_neck (fretting hand, back of neck ~fret 5), grip_body (picking-hand palm
anchor on the top near the bridge), strum (pick point over the strings), strap_top, strap_bottom (strap buttons), body_bottom (tail
end of body), body_top (neck end of body / neck joint), headstock_end (tip of headstock)."""
import bpy, bmesh, sys, math, mathutils, numpy as np
from mathutils import Vector as V3, Matrix
out_dir = sys.argv[sys.argv.index('--') + 1]
MM = 0.001
ROT = Matrix.Rotation(math.radians(90), 4, 'X')   # local (x, y=bass, z=top) -> Blender (x, -z, y) -> glTF (x, y, z)

def mat(name, hexcol, rough=0.45, metal=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    c = [int(hexcol[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    b.inputs['Base Color'].default_value = (*[cc ** 2.2 for cc in c], 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    return m

def chaikin(pts, n=3):
    P = np.array(pts, float)
    for _ in range(n):
        Q = []
        for i in range(len(P)):
            a, b = P[i], P[(i + 1) % len(P)]
            Q += [0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b]
        P = np.array(Q)
    return P

def slab(name, outline_mm, z0, z1, material, bevel=0.0):
    """extrude a 2D outline (mm, local x/y) between local z0..z1 (m)."""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    vb = [bm.verts.new((x * MM, y * MM, z0)) for x, y in outline_mm]
    f = bm.faces.new(vb)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)]: v.co.z = z1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(material)
    if bevel > 0:
        m = o.modifiers.new('bv', 'BEVEL'); m.width = bevel; m.segments = 3; m.limit_method = 'ANGLE'
    return o

def box(name, x0, x1, y0, y1, z0, z1, material, taper=None):
    """box in local mm (x,y) and m (z); taper=(y0b,y1b) gives the far (x1) end its own width."""
    yb0, yb1 = taper if taper else (y0, y1)
    pts = [(x0, y0), (x1, yb0), (x1, yb1), (x0, y1)]
    return slab(name, pts, z0, z1, material)

def cyl(name, p, d, r, length, material, verts=12):
    p = V3(p); d = V3(d).normalized()
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=length, location=p + d * length / 2)
    o = bpy.context.active_object; o.name = name; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    o.data.materials.append(material); return o

def empty(name, p):
    e = bpy.data.objects.new(name, None); e.empty_display_size = 0.03; e.empty_display_type = 'ARROWS'
    bpy.context.scene.collection.objects.link(e); e.location = V3(p); return e

def finish(fn, empties):
    objs = [o for o in bpy.context.scene.objects]
    for o in objs:
        if o.type == 'MESH':
            for m in list(o.modifiers):
                bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=m.name)
    for o in objs:   # local frame -> Blender frame
        o.matrix_world = ROT @ o.matrix_world
    meshes = [o for o in objs if o.type == 'MESH']
    for o in bpy.context.scene.objects: o.select_set(False)
    for o in meshes: o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.join(); body = bpy.context.active_object; body.name = fn.split('/')[-1][:-4]
    # empties: identity rotation in Blender == glTF axes (X neck, Y bass/up, Z top) after the exporter's Y-up conversion
    for e in empties: e.matrix_world = Matrix.Translation(e.matrix_world.translation)
    bpy.ops.object.shade_smooth_by_angle() if hasattr(bpy.ops.object, 'shade_smooth_by_angle') else None
    for o in bpy.context.scene.objects: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=fn, export_format='GLB', use_selection=True, export_yup=True, export_animations=False)
    dims = body.dimensions
    print('EXPORT', fn, 'dims (blender x,y,z) m', [round(d, 3) for d in dims])

# ---------------------------------------------------------------- Stratocaster (Max) -- ~968 mm long, 648 mm scale
bpy.ops.wm.read_factory_settings(use_empty=True)
wood = mat('strat_body_natural', 'd9b27a', 0.35); guard = mat('pickguard_white', 'f3f0e8', 0.4); maple = mat('maple_neck', 'e6c690', 0.4)
rose = mat('rosewood_board', '3b2418', 0.6); chrome = mat('chrome', 'cfcfd2', 0.25, 1.0); black = mat('black', '1a1a1a', 0.5)
body_out = [(-230, 0), (-220, -80), (-190, -140), (-140, -165), (-80, -163), (-30, -140), (10, -118), (50, -112), (90, -120),
            (130, -125), (165, -118), (180, -100), (175, -80), (150, -60), (132, -40), (130, -28), (130, 28), (150, 45), (185, 65),
            (215, 85), (228, 105), (222, 125), (200, 135), (160, 140), (110, 145), (60, 135), (20, 125), (-20, 140), (-70, 162),
            (-130, 168), (-185, 145), (-218, 90)]
T = 45 * MM
B_OUT = chaikin(body_out, 3)
slab('strat_body', B_OUT[::-1], -T / 2, T / 2, wood, bevel=0.006)
guard_out = [(-150, -40), (-120, -95), (-60, -105), (0, -90), (60, -85), (115, -95), (128, -30), (128, 30), (140, 60), (120, 95),
             (60, 100), (0, 92), (-60, 100), (-120, 80), (-155, 30)]
slab('strat_guard', chaikin(guard_out, 2)[::-1], T / 2, T / 2 + 2.5 * MM, guard)
for i, px in enumerate((-95, -10, 70)):   # pickups
    box(f'pickup{i}', px - 9, px + 9, -35, 35, T / 2 + 2.5 * MM, T / 2 + 6 * MM, guard)
box('bridge', -150, -122, -38, 38, T / 2, T / 2 + 9 * MM, chrome)
NUT = -136 + 648   # bridge saddle line ~ -136 mm -> nut at +512 mm
box('neck', 110, NUT, -28, 28, T / 2 - 22 * MM, T / 2 + 3 * MM, maple, taper=(-21, 21))
box('fretboard', 110, NUT, -28, 28, T / 2 + 3 * MM, T / 2 + 9 * MM, rose, taper=(-21, 21))
HS_END = NUT + 190
head = [(NUT, -21), (NUT + 40, -28), (NUT + 150, -30), (HS_END, -22), (HS_END - 5, 12), (NUT + 150, 38), (NUT + 90, 45), (NUT + 40, 30), (NUT, 21)]
slab('headstock', chaikin(head, 2)[::-1], T / 2 - 4 * MM, T / 2 + 10 * MM, maple)
for i in range(6):
    cyl(f'peg{i}', ((NUT + 30 + i * 25) * MM, 30 * MM if i < 5 else 28 * MM, T / 2 + 10 * MM), (0, 0, 1), 4.5 * MM, 12 * MM, chrome)
for i in range(6):   # strings bridge -> nut
    y = (-25 + i * 10) * MM * 0.8
    cyl(f'string{i}', (-136 * MM, y, T / 2 + 10 * MM), ((NUT + 136) * MM, y * 0.85 - y, 0), 0.5 * MM, (NUT + 136) * MM, chrome, verts=6)
E = [empty('grip_neck', ((NUT - 130) * MM, 0, T / 2 - 15 * MM)),           # ~fret 5, behind the neck
     empty('grip_body', (-60 * MM, -95 * MM, T / 2 + 30 * MM)),             # picking palm anchor over the treble lower bout
     empty('strum', (25 * MM, 0, T / 2 + 12 * MM)),                         # between neck pickup and neck end, on the strings
     empty('strap_top', (226 * MM, 112 * MM, 0)),                          # upper (bass) horn button
     empty('strap_bottom', (-230 * MM, 0, 0)),                             # tail button
     empty('body_bottom', (-230 * MM, 0, 0)), empty('body_top', (130 * MM, 0, 0)), empty('headstock_end', (HS_END * MM, 0, 0))]
finish(f'{out_dir}/strat.glb', E)

# ---------------------------------------------------------------- OM-style acoustic (Charlie) -- ~965 mm long, 645 mm scale
bpy.ops.wm.read_factory_settings(use_empty=True)
top = mat('spruce_top_sunset', 'd9934a', 0.4); sides = mat('mahogany_back_sides', '6b3a1e', 0.45); neckm = mat('mahogany_neck', '7a4424', 0.5)
rose = mat('rosewood_board', '3b2418', 0.6); dark = mat('soundhole', '120c08', 0.9); chrome = mat('chrome', 'cfcfd2', 0.25, 1.0)
cream = mat('binding', 'efe3c8', 0.4)
xs = np.linspace(-250, 250, 120)
def halfw(x):
    lo = 195 * np.sqrt(np.clip(1 - ((x + 105) / 148) ** 2, 0, 1))
    up = 148 * np.sqrt(np.clip(1 - ((x - 120) / 132) ** 2, 0, 1))
    w = np.maximum(lo, up)
    return np.maximum(w, 132 * np.exp(-((x - 15) / 95) ** 2))
hw = halfw(xs); hw[0] = hw[-1] = 0.0
out = [(x, -w) for x, w in zip(xs, hw)] + [(x, w) for x, w in zip(xs[::-1], hw[::-1])]
out = chaikin(out, 1)
# drop duplicate points at the ends
o2 = [out[0]]
for p in out[1:]:
    if np.linalg.norm(p - o2[-1]) > 0.5: o2.append(p)
out = np.array(o2)
D = 100 * MM
slab('ac_sides', out[::-1], -D / 2, D / 2 - 3 * MM, sides, bevel=0.004)
slab('ac_top', out[::-1], D / 2 - 3 * MM, D / 2, top)
th = np.linspace(0, 2 * np.pi, 40, endpoint=False)
slab('soundhole', [(90 + 50 * math.cos(t), 50 * math.sin(t)) for t in th], D / 2, D / 2 + 0.6 * MM, dark)
slab('rosette', [(90 + 56 * math.cos(t), 56 * math.sin(t)) for t in th], D / 2, D / 2 + 0.3 * MM, cream)
box('ac_bridge', -125, -100, -75, 75, D / 2, D / 2 + 8 * MM, mat('ebony', '1e1410', 0.5))
NUT = -112 + 645   # saddle ~ -112 mm
box('ac_neck', 240, NUT, -28, 28, D / 2 - 24 * MM, D / 2 + 2 * MM, neckm, taper=(-22, 22))
box('ac_board', 160, NUT, -28, 28, D / 2 + 2 * MM, D / 2 + 8 * MM, rose, taper=(-22, 22))
HS_END = NUT + 180
slab('ac_head', chaikin([(NUT, -24), (HS_END, -30), (HS_END, 30), (NUT, 24)], 1)[::-1], D / 2 - 6 * MM, D / 2 + 9 * MM, neckm)
for i in range(3):
    for s in (-1, 1):
        cyl(f'peg{i}{s}', ((NUT + 45 + i * 45) * MM, s * 30 * MM, D / 2 + 2 * MM), (0, s, 0), 4 * MM, 22 * MM, chrome)
for i in range(6):
    y = (-27 + i * 11) * MM
    cyl(f'string{i}', (-112 * MM, y, D / 2 + 9 * MM), ((NUT + 112) * MM, y * 0.8 - y, 0), 0.5 * MM, (NUT + 112) * MM, chrome, verts=6)
E = [empty('grip_neck', ((NUT - 130) * MM, 0, D / 2 - 18 * MM)),
     empty('grip_body', (-40 * MM, -150 * MM, D / 2 + 25 * MM)),            # forearm/palm over the lower bout edge
     empty('strum', (70 * MM, 0, D / 2 + 12 * MM)),                         # over the sound hole (bridge side)
     empty('strap_top', (250 * MM, 0, -D / 2)),                             # neck-heel button
     empty('strap_bottom', (-250 * MM, 0, 0)),                              # end pin
     empty('body_bottom', (-250 * MM, 0, 0)), empty('body_top', (250 * MM, 0, 0)), empty('headstock_end', (HS_END * MM, 0, 0))]
finish(f'{out_dir}/acoustic.glb', E)
