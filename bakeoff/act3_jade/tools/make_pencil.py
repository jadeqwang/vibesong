"""make_pencil.py (Blender 4.5 headless): Jade's canonical pencil prop, one model, two colourways -> one glb with nodes
pencil_blue (BLUE eraser, RAINBOW core) and pencil_pink (PINK/ORANGE eraser, GRAPHITE core). Canon: jade-character-rules (yellow
hex body, never matching caps). Real pencil proportions (mm) scaled uniformly by K.
Frame (glTF): +Y = along the pencil toward the eraser cap, tip point at the origin; hex flats face +-X.
blender -b --python make_pencil.py -- OUT.glb [K]
"""
import bpy, bmesh, sys, math
from mathutils import Vector as V3, Matrix

a = sys.argv[sys.argv.index('--') + 1:]
OUT = a[0]; K = float(a[1]) if len(a) > 1 else 1.3
MM = 0.001 * K
# real HB pencil (mm): hex 7.2 across flats, lead 2.2 (colour core 3.8), cone 17, body 143, ferrule 12 (+2 ribs), eraser 5 exposed
D = dict(flats=7.2, lead=2.2, rainbow_lead=3.6, lead_len=3.0, cone=17.0, body=143.0, ferrule=12.0, eraser=5.5, eraser_d=6.6)
COL = dict(yellow=(0xf2, 0xc2, 0x1b), yellow_edge=(0xe0, 0xa8, 0x10), wood=(0xe8, 0xc9, 0xa0), graphite=(0x3a, 0x3a, 0x40),
           ferrule=(0xc9, 0xcc, 0xd4), blue=(0x2f, 0x6b, 0xff), pink=(0xff, 0x7a, 0x86))
RAINBOW = [(0xff, 0x4d, 0x6d), (0xff, 0x7a, 0x3d), (0xff, 0xe1, 0x4d), (0x4f, 0xd0, 0x6a), (0x2b, 0xb4, 0xe8), (0x6a, 0x5c, 0xff)]

bpy.ops.wm.read_factory_settings(use_empty=True)
MATS = {}
def mat(name, rgb, rough=0.55, metal=0.0):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*[(c / 255) ** 2.2 for c in rgb], 1)
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    MATS[name] = m; return m


def ring(bm, n, r, z, rot=0.0):
    return [bm.verts.new((r * math.cos(rot + 2 * math.pi * k / n), r * math.sin(rot + 2 * math.pi * k / n), z)) for k in range(n)]


def build(variant):
    """built along +Z (Blender), tip at z=0; rotated to glTF +Y by the exporter (Blender Z up -> glTF Y up)"""
    me = bpy.data.meshes.new('pencil_' + variant); ob = bpy.data.objects.new('pencil_' + variant, me)
    bpy.context.scene.collection.objects.link(ob)
    bm = bmesh.new()
    mats = []
    def mi(m):
        if m not in mats: mats.append(m)
        return mats.index(m)
    rain = variant == 'blue'
    Rc = D['flats'] / 2 / math.cos(math.pi / 6) * MM        # hex corner radius
    rl = (D['rainbow_lead'] if rain else D['lead']) / 2 * MM
    z0 = 0.0; z1 = D['lead_len'] * MM; z2 = z1 + D['cone'] * MM; z3 = z2 + D['body'] * MM; z4 = z3 + D['ferrule'] * MM; z5 = z4 + D['eraser'] * MM
    tip = bm.verts.new((0, 0, z0))
    L1 = ring(bm, 6, rl, z1)
    # lead cone: 6 wedges (rainbow core = one colour per wedge; graphite = one dark grey)
    for k in range(6):
        f = bm.faces.new((tip, L1[k], L1[(k + 1) % 6]))
        f.material_index = mi(mat('core_%d' % k, RAINBOW[k], 0.45) if rain else mat('graphite', COL['graphite'], 0.35, 0.3))
    # sharpened wood cone (scalloped look comes from the hex corners meeting the round cut)
    W = ring(bm, 6, Rc * 0.98, z2)
    for k in range(6):
        f = bm.faces.new((L1[k], W[k], W[(k + 1) % 6], L1[(k + 1) % 6])); f.material_index = mi(mat('wood', COL['wood'], 0.8))
    # hex body (flat faces yellow, the six corner strips a touch darker)
    H0 = ring(bm, 6, Rc, z2 + 0.0005 * K); H1 = ring(bm, 6, Rc, z3)
    for k in range(6):
        f = bm.faces.new((W[k], H0[k], H0[(k + 1) % 6], W[(k + 1) % 6])); f.material_index = mi(mat('yellow', COL['yellow'], 0.5))
        f = bm.faces.new((H0[k], H1[k], H1[(k + 1) % 6], H0[(k + 1) % 6])); f.material_index = mi(mat('yellow', COL['yellow'], 0.5))
    # ferrule: round, 16 sides, two raised ribs
    rf = Rc * 1.02; prev = ring(bm, 16, rf, z3)
    hexcap = bm.faces.new(H1[::-1]); hexcap.material_index = mi(mat('yellow', COL['yellow']))
    zs = [z3 + D['ferrule'] * MM * t for t in (0.0, 0.2, 0.25, 0.3, 0.7, 0.75, 0.8, 1.0)]
    rs = [rf, rf, rf * 1.06, rf, rf, rf * 1.06, rf, rf]
    for zz, rr in zip(zs[1:], rs[1:]):
        cur = ring(bm, 16, rr, zz)
        for k in range(16):
            f = bm.faces.new((prev[k], cur[k], cur[(k + 1) % 16], prev[(k + 1) % 16])); f.material_index = mi(mat('ferrule', COL['ferrule'], 0.3, 0.8))
        prev = cur
    # eraser (rounded top)
    re = D['eraser_d'] / 2 * MM
    cap_col = mat('eraser_' + variant, COL[variant], 0.85)
    base = ring(bm, 16, re, z4)
    f = bm.faces.new(prev[::-1]); f.material_index = mi(mat('ferrule', COL['ferrule'], 0.3, 0.8))
    prev = base
    for t in (0.6, 0.85, 1.0):
        zz = z4 + (z5 - z4) * t; rr = re * (1.0 if t < 0.7 else (0.85 if t < 0.9 else 0.55))
        cur = ring(bm, 16, rr, zz)
        for k in range(16):
            f = bm.faces.new((prev[k], cur[k], cur[(k + 1) % 16], prev[(k + 1) % 16])); f.material_index = mi(cap_col)
        prev = cur
    top = bm.verts.new((0, 0, z5 + 0.3 * MM))
    for k in range(16):
        f = bm.faces.new((prev[k], prev[(k + 1) % 16], top)); f.material_index = mi(cap_col)
    # the ferrule/eraser base ring under the ferrule is hidden; skip
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    for p in me.polygons: p.use_smooth = False
    # Blender +Z -> after export glTF +Y; keep the object unrotated
    return ob, z5

for v in ('blue', 'pink'):
    ob, L = build(v)
    ob['length_m'] = L; ob['corner_radius_m'] = D['flats'] / 2 / math.cos(math.pi / 6) * MM; ob['flats_m'] = D['flats'] * MM
    ob['K'] = K
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_extras=True, export_yup=True, export_apply=True)
print('PENCIL length %.4f m, hex %.4f m across flats, K %.2f' % (L, D['flats'] * MM, K))
