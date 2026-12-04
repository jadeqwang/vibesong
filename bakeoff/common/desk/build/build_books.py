"""Two giant hardcover books (x85 desk scale): SYNTAX (faded red cloth) and MANUAL (dark blue cloth).

Shape: Poly Haven `book_encyclopedia_set_01` (CC0), volume book01, rescaled to 2.55 x 14.45 x 20.4 m (24 x 17 x 3 cm at x85);
its own textures are discarded. Cloth atlas with titles + edge wear and page lines come from prep_textures.py.
Each glb: upright at the origin, base at y = 0, spine facing +Z (glTF), front cover facing +X.
Run: blender -b --factory-startup --python bakeoff/common/desk/build/build_books.py
"""
import bpy, bmesh, os
from mathutils import Vector, Matrix

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TEX = os.path.join(ROOT, "tex")
SRC = os.path.join(ROOT, "_dl", "book_encyclopedia_set_01", "book_encyclopedia_set_01_2k.gltf")
BT, BW, BH = 2.55, 14.45, 20.4
PPM, AW = 128, 4096
AH = int(BH * PPM)
FW, SW = int(BW * PPM) / AW, int(BT * PPM) / AW   # atlas u widths


def tex_node(nt, name, noncolor=False):
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(os.path.join(TEX, name), check_existing=True)
    if noncolor:
        t.image.colorspace_settings.name = "Non-Color"
    return t


def material(name, albedo, normal, rough, nstr=0.6):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    nt.links.new(tex_node(nt, albedo).outputs["Color"], b.inputs["Base Color"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value = nstr
    nt.links.new(tex_node(nt, normal, True).outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    return m


def build(title, cloth_png, out_name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=SRC)
    keep = bpy.data.objects["book_encyclopedia_set_01_book01"]
    for o in list(bpy.data.objects):
        if o is not keep and o.type == "MESH":
            bpy.data.objects.remove(o)
    keep.parent = None
    bpy.context.view_layer.objects.active = keep
    keep.select_set(True)
    me = keep.data
    me.transform(keep.matrix_world)
    keep.matrix_world = Matrix.Identity(4)
    for o in list(bpy.data.objects):
        if o.type != "MESH":
            bpy.data.objects.remove(o)
    cover_i = [i for i, m in enumerate(me.materials) if "cover" in m.name][0]
    vs = [v.co.copy() for v in me.vertices]
    mn = Vector([min(v[i] for v in vs) for i in range(3)])
    mx = Vector([max(v[i] for v in vs) for i in range(3)])
    # spine side: the Y side where the page block comes closest to the cover extent
    pv = set(vi for p in me.polygons if p.material_index != cover_i for vi in p.vertices)
    py = [me.vertices[i].co.y for i in pv]
    gap_lo, gap_hi = min(py) - mn.y, mx.y - max(py)
    spine_neg = gap_lo < gap_hi   # boards overhang the fore-edge; the rounded spine hugs the block
    c = (mn + mx) / 2
    sx, sy, sz = BT / (mx.x - mn.x), BW / (mx.y - mn.y), BH / (mx.z - mn.z)
    flip = 1 if spine_neg else -1      # want spine at -Y (Blender) = +Z glTF
    for v in me.vertices:
        p = v.co - c
        v.co = Vector((p.x * sx * flip, p.y * sy * flip, p.z * sz + BH / 2))
    # front cover should face +X: decide by which board the page block hugs? encyclopedia is symmetric; take +X as front
    me.update()
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.normal_update()
    uvl = bm.loops.layers.uv.verify()
    x0, x1, y0, y1 = -BT / 2, BT / 2, -BW / 2, BW / 2
    for f in bm.faces:
        n = f.normal
        for l in f.loops:
            p = l.vert.co
            if f.material_index == cover_i:
                v = p.z / BH
                ax = max(range(3), key=lambda i: abs(n[i]))
                if ax == 0 and n.x > 0:      # front cover, seen from +X: right = +Y, spine (y0) on the left
                    u = (p.y - y0) / BW * FW
                elif ax == 0:                # back cover, seen from -X: right = -Y
                    u = FW + (y1 - p.y) / BW * FW
                elif ax == 1 and n.y < 0:    # spine, seen from -Y: right = +X
                    u = 2 * FW + (p.x - x0) / BT * SW
                else:                        # board edges, head/tail: plain worn cloth strip
                    u = 2 * FW + SW + 0.004 + 0.01 * ((p.x - x0) / BT)
                    v = 0.5 + 0.02 * ((p.y - y0) / BW) if ax == 2 else v
                l[uvl].uv = (u, v)
            else:                            # page block: v across the thickness (pages), u along the edge
                ax = max(range(3), key=lambda i: abs(n[i]))
                along = p.z if ax != 2 else p.y
                l[uvl].uv = (along / 2.0, p.x / 1.0)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    is_cover = [p.material_index == cover_i for p in me.polygons]
    me.materials.clear()
    m_cloth = material(f"cloth_{title.lower()}", cloth_png, "book_cloth_normal.png", 0.82, 0.5)
    m_pages = material("pages", "book_pages.png", "book_pages_normal.png", 0.9, 0.8)
    me.materials.append(m_cloth)
    me.materials.append(m_pages)
    for p in me.polygons:
        p.material_index = 0 if is_cover[p.index] else 1
    keep.name = me.name = f"book_{title.lower()}"
    out = os.path.join(ROOT, out_name)
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_yup=True, export_image_format="JPEG",
                              export_jpeg_quality=90, export_animations=False)
    print("EXPORTED", out, "spine_neg", spine_neg, "dims", [round(d, 2) for d in keep.dimensions])


build("SYNTAX", "book_syntax_cloth.png", "book_syntax.glb")
build("MANUAL", "book_manual_cloth.png", "book_manual.glb")
