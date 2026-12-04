"""Giant roll of MASKING TAPE lying flat = the round band stage (x85 desk scale). -> bakeoff/common/desk/tape_stage.glb

ORIGIN CONVENTION: origin = centre of the STAGE DECK TOP. y = 0 (glTF) is the deck top (the dancing floor).
The tape winding and cardboard core stand LIP = 5 cm proud of the deck (y = +0.05), the roll's base is at y = -1.50.
So place the glb at (x, desk_height + 1.50, z) to rest on the desk/page.
  tape winding  r 3.50 .. 5.00 m (outer diameter 10 m), height 1.55 m (18 mm tape x 85 ~ 1.5 m)
  core          r 3.25 .. 3.50 m (core inner diameter 6.5 m, wall 0.25 m), brown cardboard
  deck          r 3.25 m paper-white boards, top at y = 0
  tape_end      loose peeling end on the front-right (-Z..+X quadrant in glTF), resting on the base plane y = -1.50
Run: blender -b --factory-startup --python bakeoff/common/desk/build/build_tape_stage.py
"""
import bpy, bmesh, math, os, random
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TEX = os.path.join(ROOT, "tex")
R_OUT, R_CORE, R_IN = 5.0, 3.5, 3.25
TOP, BOT = 0.05, -1.50
NSEG = 288
random.seed(85)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def tex_node(nt, name, noncolor=False):
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(os.path.join(TEX, name), check_existing=True)
    if noncolor:
        t.image.colorspace_settings.name = "Non-Color"
    return t


def material(name, albedo, normal=None, rough=0.6, nstr=0.6, double=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    nt.links.new(tex_node(nt, albedo).outputs["Color"], b.inputs["Base Color"])
    if normal:
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = nstr
        nt.links.new(tex_node(nt, normal, True).outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    m.use_backface_culling = not double
    return m


M_SIDE = material("tape_crepe", "tape_side.png", "tape_side_normal.png", 0.42, 0.7, double=True)
M_TOP = material("tape_layers", "tape_top.png", "tape_top_normal.png", 0.55, 0.5)
M_CORE = material("cardboard_core", "tape_core.png", None, 0.85)
M_DECK = material("deck_boards", "tape_deck.png", None, 0.7)


def obj(name, bm, m):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    me.materials.append(m)
    return o


def wobble(a):  # tiny unevenness of the winding
    return 0.012 * math.sin(3 * a + 0.4) + 0.006 * math.sin(7 * a + 1.3)


def cylinder(name, r_fn, z0, z1, m, inward=False, u_tile=2.0, nz=6):
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    rows = []
    for j in range(nz + 1):
        z = z0 + (z1 - z0) * j / nz
        rows.append([bm.verts.new((r_fn(2 * math.pi * k / NSEG) * math.cos(2 * math.pi * k / NSEG),
                                   r_fn(2 * math.pi * k / NSEG) * math.sin(2 * math.pi * k / NSEG), z)) for k in range(NSEG)])
    circ = 2 * math.pi * r_fn(0)
    for j in range(nz):
        for k in range(NSEG):
            k2 = (k + 1) % NSEG
            q = [rows[j][k], rows[j][k2], rows[j + 1][k2], rows[j + 1][k]]
            if inward:
                q.reverse()
            f = bm.faces.new(q)
            for l in f.loops:
                kk = rows[j].index(l.vert) if l.vert in rows[j] else rows[j + 1].index(l.vert)
                if k2 == 0 and kk == 0:
                    kk = NSEG
                jj = j if l.vert in rows[j] else j + 1
                l[uvl].uv = (kk / NSEG * circ / u_tile, (z0 + (z1 - z0) * jj / nz - BOT) / (TOP - BOT))
            f.smooth = True
    return obj(name, bm, m)


def annulus(name, r0_fn, r1_fn, z, m, down=False, u_tiles=8, nr=4, vmap=None):
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    rings = []
    for j in range(nr + 1):
        ring = []
        for k in range(NSEG):
            a = 2 * math.pi * k / NSEG
            r = r0_fn(a) + (r1_fn(a) - r0_fn(a)) * j / nr
            ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
        rings.append(ring)
    for j in range(nr):
        for k in range(NSEG):
            k2 = (k + 1) % NSEG
            q = [rings[j][k], rings[j][k2], rings[j + 1][k2], rings[j + 1][k]]
            if not down:   # (tangent x radial) points down: reverse for an upward-facing top
                q.reverse()
            f = bm.faces.new(q)
            for l in f.loops:
                for jj in (j, j + 1):
                    if l.vert in rings[jj]:
                        kk = rings[jj].index(l.vert)
                        if k2 == 0 and kk == 0:
                            kk = NSEG
                        uv = (kk / NSEG * u_tiles, jj / nr)
                        if vmap:
                            uv = vmap(uv)
                        l[uvl].uv = uv
    return obj(name, bm, m)


r_out = lambda a: R_OUT + wobble(a)
side = cylinder("tape_side", r_out, BOT, TOP, M_SIDE, u_tile=2.0)
# top winding face: v across the radius = layer lines (1024 px rows ~ 1.5 m)
top = annulus("tape_top", lambda a: R_CORE, r_out, TOP, M_TOP, u_tiles=16, nr=6)
bot = annulus("tape_bottom", lambda a: R_CORE, r_out, BOT, M_TOP, down=True, u_tiles=16, nr=2)
core_top = annulus("core_top", lambda a: R_IN, lambda a: R_CORE, TOP, M_CORE, u_tiles=48, nr=2, vmap=lambda uv: (uv[0], uv[1] * 0.25))
core_wall = cylinder("core_inner_wall", lambda a: R_IN, -0.25, TOP, M_CORE, inward=True, u_tile=1.0, nz=1)
# deck: disc of paper-white boards, top at 0 (planar UV, 3.2 m per texture tile = 8 boards of 0.4 m)
bm = bmesh.new()
uvl = bm.loops.layers.uv.new("UVMap")
cen = bm.verts.new((0, 0, 0))
ring = [bm.verts.new((R_IN * math.cos(2 * math.pi * k / NSEG), R_IN * math.sin(2 * math.pi * k / NSEG), 0)) for k in range(NSEG)]
for k in range(NSEG):
    f = bm.faces.new([cen, ring[k], ring[(k + 1) % NSEG]])
    for l in f.loops:
        l[uvl].uv = (l.vert.co.x / 3.2, l.vert.co.y / 3.2)
deck = obj("deck", bm, M_DECK)

# loose peeling end: leaves the outer surface tangentially at angle A0, curls out, top edge droops, bottom on the base
A0 = math.radians(-50)
LP, NS, NZ = 2.6, 40, 10
bm = bmesh.new()
uvl = bm.loops.layers.uv.new("UVMap")
grid = []
P0 = Vector((math.cos(A0), math.sin(A0), 0)) * (R_OUT + wobble(A0) + 0.006)
T = Vector((-math.sin(A0), math.cos(A0), 0))   # counter-clockwise tangent
N = Vector((math.cos(A0), math.sin(A0), 0))
# end of the tape lies on the roll first for a stretch (from A0 - 0.35 rad), then lifts off
lie = 18
for i in range(NS + 1):
    if i <= lie:
        a = A0 - 0.35 * (1 - i / lie)
        base = Vector((math.cos(a), math.sin(a), 0)) * (R_OUT + wobble(a) + 0.006)
        s = 0.0
    else:
        s = LP * (i - lie) / (NS - lie)
        base = P0 + T * s + N * (0.55 * (s / LP) ** 1.6)
    row = []
    for j in range(NZ + 1):
        t = j / NZ
        droop = 0.45 * (s / LP) ** 2
        z = BOT + 0.003 + (TOP - 0.004 - droop - BOT - 0.003) * t
        p = base + N * (0.03 * math.sin(4 * s + 2 * t) * (s / LP))
        if i == NS:
            p = p - T * random.uniform(0, 0.06)   # torn end
        row.append(bm.verts.new((p.x, p.y, z)))
    grid.append(row)
for i in range(NS):
    for j in range(NZ):
        q = [grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]]
        f = bm.faces.new(q)
        for l in f.loops:
            ii = next(k for k in (i, i + 1) if l.vert in grid[k])
            jj = grid[ii].index(l.vert)
            l[uvl].uv = (ii / NS * 1.6, jj / NZ)
        f.smooth = True
bm.normal_update()
for f in bm.faces:
    c = f.calc_center_median()
    if f.normal.dot(Vector((c.x, c.y, 0))) < 0:
        f.normal_flip()
end = obj("tape_end", bm, M_SIDE)
sol = end.modifiers.new("thick", "SOLIDIFY")
sol.thickness = 0.012
sol.offset = 1.0
bpy.context.view_layer.objects.active = end
bpy.ops.object.modifier_apply(modifier="thick")

for o in (side, top, bot, core_top, core_wall, deck):
    for p in o.data.polygons:
        p.use_smooth = True
root = bpy.data.objects.new("TapeStage", None)
sc.collection.objects.link(root)
for o in list(sc.objects):
    if o is not root:
        o.parent = root
out = os.path.join(ROOT, "tape_stage.glb")
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_yup=True, export_image_format="JPEG",
                          export_jpeg_quality=90, export_animations=False)
print("EXPORTED", out)
