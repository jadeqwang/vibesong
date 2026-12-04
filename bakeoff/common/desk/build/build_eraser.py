"""Build the refined ERASER (art direction 10.4 + corrections 11) -> bakeoff/common/desk/eraser.glb

Run (CPU, no GPU lock needed):
  /home/jade/opt/blender-4.5.17-linux-x64/blender -b --factory-startup --python bakeoff/common/desk/build/build_eraser.py
Needs bakeoff/common/desk/tex/*.png from prep_textures.py.

Blender frame: Z up, front faces -Y (= glTF +Z), base at z = 0.  glTF: metres, +Y up, front +Z, base y = 0.
Scene graph (glTF node names):
  Eraser (empty)
    EraserRig (armature; bones Root, Spring_FlapL1/L2, Spring_FlapR1/R2; L = character's left = +X)
      block      mesh, mat rubber_pink, shape keys squash, wear; weighted 100% Root
      grime      overlay shell (+3 mm), mat grime_graphite (alpha BLEND), same shape keys; hide / fade alpha = clean look
      face       flat graphite decal (+6 mm), mat face_sleepy (alpha BLEND), same shape keys
      face_awake same decal, mat face_awake (texture eraser_face_awake.png); hide one of face / face_awake
      sleeve     paper sleeve + two torn flaps, mat sleeve_paper (double sided), shape key squash
    crumbs (empty) -> crumb_00..crumb_13 small separate rubber meshes resting on y = 0 (for rigid bodies)
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TEX = os.path.join(ROOT, "tex")
OUT_GLB = os.path.join(ROOT, "eraser.glb")
OUT_BLEND = os.path.join(ROOT, "out", "eraser_build.blend")
random.seed(2011)

# ---------------------------------------------------------------- dimensions (small state, chest-high on the band)
H = 1.30            # height
W = 0.82            # width (H/W = 1.59)
D = 0.46            # depth (front to back)
HX, HY, HZ = W / 2, D / 2, H / 2
R_BASE = 0.055      # edge radius, base (soft but still a block)
R_WEAR_TOP, R_WEAR_BOT = 0.14, 0.20   # wear key: more rounded, the working (bottom) edge most
R_MAX = 0.21        # sampling band near edges
SLV_OFF = 0.014     # sleeve stands off the rubber
SLV_Z0, SLV_Z1 = 0.10, 0.68   # sleeve covers 0.58 m = 44.6 % of H
FACE_W, FACE_Z0, FACE_Z1 = 0.70, 0.70, 1.29

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def r_wear(z):
    return R_WEAR_BOT + (R_WEAR_TOP - R_WEAR_BOT) * smooth((z - 0.05) / 0.45)


def round_map(p, r, off=0.0):
    """Cube-surface point p (centre-relative) -> rounded box surface of edge radius r, pushed out by off."""
    h = (HX, HY, HZ)
    inner = Vector([max(-(h[i] - r), min(h[i] - r, p[i])) for i in range(3)])
    d = p - inner
    if d.length < 1e-9:
        return inner
    return inner + d.normalized() * (r + off)


def squash(v):  # v in world coords (base at z = 0)
    return Vector((v.x * 1.10, v.y * 1.10, v.z * 0.82))


def axis_samples(h, n_flat, n_round=7, extra=()):
    s = []
    for i in range(n_round):
        s.append(-h + R_MAX * i / (n_round - 1))
    for i in range(1, n_flat):
        s.append(-h + R_MAX + (2 * (h - R_MAX)) * i / n_flat)
    for i in range(n_round):
        s.append(h - R_MAX + R_MAX * i / (n_round - 1))
    s += list(extra)
    s = sorted(set(round(x, 6) for x in s))
    return s


def perim_u(x, y, back_pos):
    """Perimeter coordinate (0..1) around the box, front centre at 0.5, seam at back centre."""
    P = 4 * HX + 4 * HY
    if abs(y - HY) < 1e-6 and (x < 0 or (x == 0 and not back_pos)):
        s = -x
    elif abs(x + HX) < 1e-6:
        s = HX + (HY - y)
    elif abs(y + HY) < 1e-6:
        s = HX + 2 * HY + (x + HX)
    elif abs(x - HX) < 1e-6:
        s = 3 * HX + 2 * HY + (y + HY)
    else:
        s = 3 * HX + 4 * HY + (HX - x)
    return s / P


def build_box_mesh(name, off, uv_mode):
    """Rounded box as a grid on the 6 cube faces; returns (obj, list of cube params per vertex)."""
    xs = axis_samples(HX, 14, extra=(0.0,))
    ys = axis_samples(HY, 8)
    zs = axis_samples(HZ, 22)
    bm = bmesh.new()
    vmap = {}
    params = []

    def V(p):
        key = tuple(round(c, 5) for c in p)
        if key not in vmap:
            v = bm.verts.new(round_map(Vector(p), R_BASE, off) + Vector((0, 0, HZ)))
            vmap[key] = v
            params.append(Vector(p))
            v.index = len(params) - 1
        return vmap[key]

    uv_data = []  # per face: list of uv per loop
    faces_def = []
    # (fixed axis, sign, axis a, axis b, samples a, samples b)
    specs = [(0, -1, 1, 2), (0, 1, 1, 2), (1, -1, 0, 2), (1, 1, 0, 2), (2, -1, 0, 1), (2, 1, 0, 1)]
    S = {0: xs, 1: ys, 2: zs}
    hh = (HX, HY, HZ)
    for (fa, sg, a, b) in specs:
        sa, sb = S[a], S[b]
        for i in range(len(sa) - 1):
            for j in range(len(sb) - 1):
                quad = []
                for (ii, jj) in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                    p = [0, 0, 0]
                    p[fa] = sg * hh[fa]
                    p[a] = sa[ii]
                    p[b] = sb[jj]
                    quad.append(p)
                # outward winding
                n = (Vector(quad[1]) - Vector(quad[0])).cross(Vector(quad[2]) - Vector(quad[0]))
                if n[fa] * sg < 0:
                    quad.reverse()
                faces_def.append((fa, sg, quad))
    for (fa, sg, quad) in faces_def:
        vs = [V(p) for p in quad]
        try:
            f = bm.faces.new(vs)
        except ValueError:
            continue
        cx = sum(p[0] for p in quad) / 4
        uvs = []
        for p in quad:
            x, y, z = p
            if uv_mode == "tile":      # rubber pores: planar per face, 0.5 m per tile
                if fa == 0:
                    uv = (y / 0.5, (z + HZ) / 0.5)
                elif fa == 1:
                    uv = (x / 0.5, (z + HZ) / 0.5)
                else:
                    uv = (x / 0.5, y / 0.5)
            else:                      # grime: wrap-around atlas, u around, v up the height
                if fa == 2:
                    uv = (0.5 + x / (4 * HX + 4 * HY), (0.02 if sg < 0 else 0.6) + (y + HY) / (4 * HX + 4 * HY))
                else:
                    uv = (perim_u(x, y, cx > 0), (z + HZ) / H)
            uvs.append(uv)
        uv_data.append((f, uvs))
    me = bpy.data.meshes.new(name)
    uvl = bm.loops.layers.uv.new("UVMap")
    for f, uvs in uv_data:
        for loop, uv in zip(f.loops, uvs):
            loop[uvl].uv = uv
    bm.verts.index_update()
    order = [None] * len(bm.verts)
    bm.to_mesh(me)
    # params by final vertex index
    par = [None] * len(me.vertices)
    for key, v in vmap.items():
        par[v.index] = Vector(key)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    for p in me.polygons:
        p.use_smooth = True
    return ob, par


def add_keys(ob, par, off, mapper=None):
    """Basis + squash + wear shape keys from cube params."""
    ob.shape_key_add(name="Basis")
    ksq = ob.shape_key_add(name="squash", from_mix=False)
    kw = ob.shape_key_add(name="wear", from_mix=False)
    for i, p in enumerate(par):
        base = round_map(p, R_BASE, off) + Vector((0, 0, HZ))
        ksq.data[i].co = squash(base)
        zw = p.z + HZ
        kw.data[i].co = round_map(p, r_wear(zw), off) + Vector((0, 0, HZ))


# ---------------------------------------------------------------- images / materials
def img(name, alpha=False, noncolor=False):
    im = bpy.data.images.load(os.path.join(TEX, name), check_existing=True)
    if noncolor:
        im.colorspace_settings.name = "Non-Color"
    if alpha:
        im.alpha_mode = "STRAIGHT"
    return im


def mat(name, base=None, base_img=None, normal_img=None, rough=0.6, alpha_img=False, blend=False, double=False,
        metallic=0.0, normal_strength=1.0, sss=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metallic
    if base is not None:
        bsdf.inputs["Base Color"].default_value = (*base, 1)
    if base_img:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = img(base_img, alpha=alpha_img)
        t.location = (-500, 200)
        nt.links.new(t.outputs["Color"], bsdf.inputs["Base Color"])
        if alpha_img:
            nt.links.new(t.outputs["Alpha"], bsdf.inputs["Alpha"])
    if normal_img:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = img(normal_img, noncolor=True)
        t.location = (-700, -300)
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = normal_strength
        nm.location = (-300, -300)
        nt.links.new(t.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    if sss:
        bsdf.inputs["Subsurface Weight"].default_value = sss
        bsdf.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.35)
        bsdf.inputs["Subsurface Scale"].default_value = 0.02
    if blend:
        m.surface_render_method = "BLENDED"
        m.use_transparency_overlap = False
    m.use_backface_culling = not double
    return m


M_RUB = mat("rubber_pink", base_img="eraser_rubber_albedo.png", normal_img="eraser_rubber_normal.png", rough=0.62,
            normal_strength=0.6, sss=0.25)
M_GRIME = mat("grime_graphite", base_img="eraser_grime.png", alpha_img=True, blend=True, rough=0.78)
M_FACE = mat("face_sleepy", base_img="eraser_face_sleepy.png", alpha_img=True, blend=True, rough=0.92)
M_FACE2 = mat("face_awake", base_img="eraser_face_awake.png", alpha_img=True, blend=True, rough=0.92)
M_SLV = mat("sleeve_paper", base_img="eraser_sleeve.png", normal_img="eraser_sleeve_normal.png", rough=0.88,
            double=True, normal_strength=0.5)
M_CRUMB = mat("crumb_rubber", base=(0.80, 0.36, 0.40), rough=0.7, sss=0.2)
M_CRUMB_G = mat("crumb_graphite", base=(0.30, 0.28, 0.30), rough=0.75)

# ---------------------------------------------------------------- block + grime shell
block, par = build_box_mesh("block", 0.0, "tile")
block.data.materials.append(M_RUB)
add_keys(block, par, 0.0)

grime, parg = build_box_mesh("grime", 0.003, "wrap")
grime.data.materials.append(M_GRIME)
add_keys(grime, parg, 0.003)


# ---------------------------------------------------------------- face decal (patch of the front surface)
def build_face(name, m):
    nu, nv = 28, 24
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    grid = []
    pars = []
    vspan = (FACE_Z1 - FACE_Z0) / FACE_W
    for j in range(nv + 1):
        row = []
        for i in range(nu + 1):
            x = -FACE_W / 2 + FACE_W * i / nu
            z = FACE_Z0 + (FACE_Z1 - FACE_Z0) * j / nv
            p = Vector((x, -HY, z - HZ))
            v = bm.verts.new(round_map(p, R_BASE, 0.006) + Vector((0, 0, HZ)))
            pars.append(p)
            row.append((v, (i / nu, 0.5 - vspan / 2 + vspan * j / nv)))
        grid.append(row)
    for j in range(nv):
        for i in range(nu):
            q = [grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]]
            f = bm.faces.new([a[0] for a in q])
            for loop, a in zip(f.loops, q):
                loop[uvl].uv = a[1]
            if f.normal.y > 0:
                f.normal_flip()
    me = bpy.data.meshes.new(name)
    bm.verts.index_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    for p in me.polygons:
        p.use_smooth = True
    ob.data.materials.append(m)
    add_keys(ob, pars, 0.006)
    return ob


face = build_face("face", M_FACE)
face2 = build_face("face_awake", M_FACE2)


# ---------------------------------------------------------------- sleeve band (+ torn top edge) and flaps
def rect_round_2d(x, y, r, off):
    p = Vector((x, y, 0))
    inner = Vector((max(-(HX - r), min(HX - r, x)), max(-(HY - r), min(HY - r, y)), 0))
    d = p - inner
    return inner + d.normalized() * (r + off) if d.length > 1e-9 else inner


def perimeter_points(n):
    """n points around the cube-param rectangle, starting at back centre, same direction as perim_u."""
    P = 4 * HX + 4 * HY
    pts = []
    for k in range(n):
        s = P * k / n
        if s < HX:
            x, y = -s, HY
        elif s < HX + 2 * HY:
            x, y = -HX, HY - (s - HX)
        elif s < 3 * HX + 2 * HY:
            x, y = -HX + (s - HX - 2 * HY), -HY
        elif s < 3 * HX + 4 * HY:
            x, y = HX, -HY + (s - 3 * HX - 2 * HY)
        else:
            x, y = HX - (s - 3 * HX - 4 * HY), HY
        pts.append((x, y, s / P))
    return pts


bm = bmesh.new()
uvl = bm.loops.layers.uv.new("UVMap")
NP, NZ = 220, 14
pp = perimeter_points(NP)
tear = [0.0] * NP
acc = 0.0
for k in range(NP):  # torn top edge: random walk + fine jag, closes on itself
    acc += random.gauss(0, 0.0035)
    tear[k] = acc
drift = tear[-1]
tear = [t - drift * k / NP + random.uniform(-0.004, 0.004) for k, t in enumerate(tear)]
rows = []
for j in range(NZ + 1):
    row = []
    for k, (x, y, u) in enumerate(pp):
        q = rect_round_2d(x, y, R_BASE, SLV_OFF)
        t = j / NZ
        z = SLV_Z0 + (SLV_Z1 - SLV_Z0) * t + (tear[k] * t if j == NZ else 0)
        if j == 0:
            z += random.uniform(-0.002, 0.002)
        row.append((bm.verts.new((q.x, q.y, z)), (u, (z - SLV_Z0) / (SLV_Z1 - SLV_Z0))))
    rows.append(row)
for j in range(NZ):
    for k in range(NP):
        k2 = (k + 1) % NP
        q = [rows[j][k], rows[j][k2], rows[j + 1][k2], rows[j + 1][k]]
        f = bm.faces.new([a[0] for a in q])
        for i, (loop, a) in enumerate(zip(f.loops, q)):
            u = a[1][0]
            if k2 == 0 and i in (1, 2):
                u = 1.0
            loop[uvl].uv = (u, a[1][1])
bm.normal_update()
for f in bm.faces:  # outward
    c = f.calc_center_median()
    if f.normal.dot(Vector((c.x, c.y, 0))) < 0:
        f.normal_flip()

flap_groups = {}


def build_flap(side):
    """Torn sleeve flap at the top front corner of one side, folding outward and down. side=+1 (L, +X) / -1 (R, -X)."""
    nu, nv = 6, 8
    x0 = side * (HX + SLV_OFF + 0.002)
    y_a, y_b = -HY + 0.01, -HY + 0.33   # along the side face, from near the front corner backward
    L = 0.30
    verts = []
    for j in range(nv + 1):         # j: outward from hinge
        t = j / nv
        ang = math.radians(8 + 40 * t)   # fold outward, curling down toward the tip
        row = []
        for i in range(nu + 1):
            s = i / nu
            y = y_a + (y_b - y_a) * s
            # flap narrows to a torn tip
            width_scale = 1.0 - 0.35 * t
            y = (y_a + y_b) / 2 + (y - (y_a + y_b) / 2) * width_scale
            dist = L * t * (1.0 + 0.12 * math.sin(7 * s + 2 * side))
            x = x0 + side * dist * math.cos(ang)
            z = SLV_Z1 - 0.015 - dist * math.sin(ang) * 0.85 + 0.04 * math.sin(math.pi * t)
            if j == nv:
                z += random.uniform(-0.012, 0.012)
                x += side * random.uniform(-0.01, 0.01)
            v = bm.verts.new((x, y, z))
            row.append((v, (0.12 + 0.06 * s + (0.0 if side > 0 else 0.5), 0.30 + 0.25 * t), t))
        verts.append(row)
    fl = []
    for j in range(nv):
        for i in range(nu):
            q = [verts[j][i], verts[j][i + 1], verts[j + 1][i + 1], verts[j + 1][i]]
            f = bm.faces.new([a[0] for a in q])
            for loop, a in zip(f.loops, q):
                loop[uvl].uv = a[1]
            fl.append(f)
    return [(a[0], a[2]) for row in verts for a in row]


flapL = build_flap(+1)
flapR = build_flap(-1)
me = bpy.data.meshes.new("sleeve")
bm.verts.index_update()
idxL = [(v.index, t) for v, t in flapL]
idxR = [(v.index, t) for v, t in flapR]
bm.to_mesh(me)
bm.free()
sleeve = bpy.data.objects.new("sleeve", me)
sc.collection.objects.link(sleeve)
for p in me.polygons:
    p.use_smooth = True
sleeve.data.materials.append(M_SLV)
sleeve.shape_key_add(name="Basis")
k = sleeve.shape_key_add(name="squash", from_mix=False)
for i, v in enumerate(me.vertices):
    k.data[i].co = squash(v.co)

# ---------------------------------------------------------------- armature
arm_d = bpy.data.armatures.new("EraserRig")
rig = bpy.data.objects.new("EraserRig", arm_d)
sc.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
eb = arm_d.edit_bones
root = eb.new("Root")
root.head, root.tail = (0, 0, 0), (0, 0, 0.35)
for side, tag in ((+1, "L"), (-1, "R")):
    yc = -HY + 0.17
    hinge = Vector((side * (HX + SLV_OFF), yc, SLV_Z1 - 0.02))
    mid = hinge + Vector((side * 0.14, 0, -0.04))
    tip = hinge + Vector((side * 0.23, 0, -0.19))
    b1 = eb.new(f"Spring_Flap{tag}1")
    b1.head, b1.tail, b1.parent = hinge, mid, root
    b2 = eb.new(f"Spring_Flap{tag}2")
    b2.head, b2.tail, b2.parent = mid, tip, b1
    b2.use_connect = True
bpy.ops.object.mode_set(mode="OBJECT")


def skin(ob, weights=None):
    ob.parent = rig
    mod = ob.modifiers.new("Armature", "ARMATURE")
    mod.object = rig
    g = ob.vertex_groups.new(name="Root")
    g.add(list(range(len(ob.data.vertices))), 1.0, "REPLACE")
    if weights:
        for tag, lst in weights.items():
            g1 = ob.vertex_groups.new(name=f"Spring_Flap{tag}1")
            g2 = ob.vertex_groups.new(name=f"Spring_Flap{tag}2")
            for i, t in lst:
                wr = max(0.0, 1 - t / 0.15)
                w2 = smooth((t - 0.35) / 0.5)
                w1 = max(0.0, 1 - wr - w2)
                g.add([i], wr, "REPLACE")
                g1.add([i], w1, "REPLACE")
                g2.add([i], w2, "REPLACE")


for ob in (block, grime, face, face2):
    skin(ob)
skin(sleeve, {"L": idxL, "R": idxR})

# ---------------------------------------------------------------- crumbs (separate meshes resting on the ground)
crumbs = bpy.data.objects.new("crumbs", None)
sc.collection.objects.link(crumbs)
top = bpy.data.objects.new("Eraser", None)
sc.collection.objects.link(top)
rig.parent = top
crumbs.parent = top
for n in range(14):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    r = random.uniform(0.014, 0.038)
    sx, sy, sz = random.uniform(0.8, 1.4), random.uniform(0.8, 1.3), random.uniform(0.55, 0.9)
    ph = [random.uniform(0, 6.28) for _ in range(3)]
    for v in bm.verts:
        c = v.co
        bump = 1 + 0.18 * math.sin(3 * c.x + ph[0]) * math.sin(3 * c.y + ph[1]) + 0.12 * math.sin(4 * c.z + ph[2])
        v.co = Vector((c.x * sx, c.y * sy, c.z * sz)) * r * bump
    me = bpy.data.meshes.new(f"crumb_{n:02d}")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(f"crumb_{n:02d}", me)
    sc.collection.objects.link(ob)
    ob.data.materials.append(M_CRUMB_G if n % 4 == 3 else M_CRUMB)
    for p in me.polygons:
        p.use_smooth = True
    # around the base, mostly front and sides
    ang = random.uniform(-math.pi * 0.95, -math.pi * 0.05) if n < 11 else random.uniform(0, math.pi)
    rad_x, rad_y = HX + random.uniform(0.03, 0.30), HY + random.uniform(0.03, 0.30)
    zmin = min(v.co.z for v in me.vertices)
    ob.location = (rad_x * math.cos(ang), rad_y * math.sin(ang), -zmin)
    ob.rotation_euler = (0, 0, random.uniform(0, 6.28))
    ob.parent = crumbs

# ---------------------------------------------------------------- export
os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
bpy.ops.export_scene.gltf(filepath=OUT_GLB, export_format="GLB", export_yup=True, export_apply=False,
                          export_morph=True, export_morph_normal=True, export_skins=True, export_animations=False,
                          export_image_format="AUTO", export_extras=False)
print("EXPORTED", OUT_GLB)
