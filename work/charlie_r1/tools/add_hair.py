# Opus cover 3 2026-12-05: install Astra's cap + curls (hair/install.py, hair/hair.blend) into a finished face build and export.
# blender -b build/SRC.blend -P tools/add_hair.py -- OUT [curls=RATIO] [cap=RATIO]
#   [sliver=M] delete curl triangles with an edge longer than M metres in their visible state (decimation threads)
#   [scalp=M] dark scalp shell: Body skin within M of the visible curls (not ears, not the forward-facing forehead), +1.2 mm
#   [clipcap=Z] delete under-cap curl triangles above Z that poke out of the cap's xy outline (threads past the brim)
#   [skintex=TAG] swap the main skin image (material JadeSkinPaint) for build/TAG_tex_final.png   [nohair=1] skip the install
#   [capdrop=MM] lower the cap's back rim by MM (smooth falloff up the crown and towards the front): closes the gap over the back curls
#   [curlmat=PREFIX] rename the curl materials PREFIX+old name (e.g. Hair_ -> viewer class 'hair' = film_hair; Lit_ -> 'soft')
#   [captex=PATH] replace the cap image (relative to work/charlie_r1; made by tools/captone.py)
#   [captilt=DEG,DZ_MM] tip the cap forward DEG about its back-bottom edge, then move it DZ mm (negative = down)
#   [fringetex=PATH] [crowntex=PATH] replace the curl images (materials Charlie_Ringlets / Charlie_Crown)
#   [eyetex=PATH] replace the eyeball image (material JadeEyePaint)
#   [temple=ZT,K,Y0] shorten the side curls hanging in FRONT of the ears (drawing: temple hair ends at the ear top): fringe verts
#       with |x|>.05, below ZT and in front of Y0 (front = -y) get z' = ZT + (z-ZT)*K, smooth over 15 mm in y and 8 mm round ZT
#   [nosetex=PATH] [liptex=PATH] replace the JadeSkinPaint_Nose / _Lip tile atlases (tools/tilemedian.py output)
#   [capmat=NAME] rename the cap material (e.g. Charlie_TwillLit -> viewer class 'soft' = lit instead of unshaded)
#   RATIO < 1 decimates that accessory (collapse on Basis; shape keys rebuilt barycentrically from the original mesh).
from pathlib import Path
import sys, bpy, numpy as np
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'hair'))
from install import install
argv = sys.argv[sys.argv.index('--') + 1:]
out = argv[0]
opt = dict(a.split('=') for a in argv[1:])

def _decimate_keyed(ob, ratio):
    """Decimate a mesh with shape keys: collapse decimation of Basis, then rebuild each key by nearest original vertex
    interpolation (barycentric on the original triangle closest to each new vertex)."""
    from mathutils.bvhtree import BVHTree
    from mathutils.geometry import barycentric_transform
    me = ob.data
    keys = [(k.name, np.array([d.co[:] for d in k.data])) for k in me.shape_keys.key_blocks]
    base = keys[0][1]
    tris = [tuple(p.vertices) for p in me.polygons]
    bvh = BVHTree.FromPolygons([tuple(v) for v in base], tris)
    ob.shape_key_clear()
    bpy.context.view_layer.objects.active = ob
    m = ob.modifiers.new('dec', 'DECIMATE'); m.ratio = ratio; m.use_collapse_triangulate = True
    # Decimate must be the first modifier to apply
    while ob.modifiers[0].name != 'dec':
        bpy.ops.object.modifier_move_up(modifier='dec')
    bpy.ops.object.modifier_apply(modifier='dec')
    newv = [v.co.copy() for v in me.vertices]
    ob.shape_key_add(name=keys[0][0])
    for name, co in keys[1:]:
        k = ob.shape_key_add(name=name)
        for i, p in enumerate(newv):
            loc, nrm, fi, dist = bvh.find_nearest(p)
            a, b, c = tris[fi][:3]
            from mathutils import Vector
            q = barycentric_transform(p, Vector(base[a]), Vector(base[b]), Vector(base[c]), Vector(co[a]), Vector(co[b]), Vector(co[c]))
            k.data[i].co = q
        k.value = 0.
    print('DECIMATED', ob.name, len(me.polygons), flush=True)

def _slivers(ob, thr):
    import bmesh
    me = ob.data; bm = bmesh.new(); bm.from_mesh(me)
    off = bm.verts.layers.shape['HatOff']; base = bm.verts.layers.shape['Basis']
    kill = []
    for f in bm.faces:
        for lay in (base, off):
            P = [v[lay] for v in f.verts]
            # visible state = the one where this face is not collapsed
            if max((P[i] - P[i - 1]).length for i in range(len(P))) > thr and min((P[i] - P[i - 1]).length for i in range(len(P))) > 1e-4:
                kill.append(f); break
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    bm.to_mesh(me); bm.free(); print('SLIVERS removed', len(kill), flush=True)

def _scalp(body, curls, thr):
    import bmesh
    from mathutils.kdtree import KDTree
    kb = curls.data.shape_keys.key_blocks
    B = np.array([d.co[:] for d in kb['Basis'].data]); H = np.array([d.co[:] for d in kb['HatOff'].data])
    # visible hair points: fringe in Basis, crown in HatOff (each is collapsed to a small blob in the other key)
    pts = np.concatenate([B, H]); spread = np.concatenate([np.linalg.norm(B - B.mean(0), axis=1), np.linalg.norm(H - H.mean(0), axis=1)])
    kd = KDTree(len(pts))
    for i, p in enumerate(pts): kd.insert(p, i)
    kd.balance()
    sc = body.copy(); sc.data = body.data.copy(); sc.name = 'CharlieScalp'; bpy.context.scene.collection.objects.link(sc)
    sc.shape_key_clear()
    ears = sc.vertex_groups.get('ears')
    bm = bmesh.new(); bm.from_mesh(sc.data); bm.verts.ensure_lookup_table(); bm.normal_update()
    dl = bm.verts.layers.deform.verify()
    keep = set()
    for v in bm.verts:
        if v.co.z < float(opt.get('scalpz', 1.40)): continue
        if ears is not None and ears.index in v[dl] and v[dl][ears.index] > .3: continue
        if -v.normal.y > .55 and v.co.z < 1.62: continue      # forward-facing forehead/face (front is -Y)
        co, i, d = kd.find(v.co)
        if d < thr: keep.add(v.index)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in keep], context='VERTS')
    for v in bm.verts: v.co += v.normal * .0012
    uv = bm.loops.layers.uv.active
    for f in bm.faces:
        f.material_index = 0
        for l in f.loops: l[uv].uv = (.5, .5)
    bm.to_mesh(sc.data); bm.free()
    sc.data.materials.clear()
    m = bpy.data.materials.new('Charlie_Scalp'); m.use_nodes = True
    im = bpy.data.images.new('scalp_px', 8, 8); im.pixels = [40 / 255, 34 / 255, 28 / 255, 1] * 64; im.pack()
    n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im
    m.node_tree.links.new(n.outputs['Color'], m.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    sc.data.materials.append(m)
    print('SCALP', len(sc.data.vertices), 'verts', len(sc.data.polygons), 'faces', flush=True)
    return sc

def _clipcap(curls, cap, z0):
    import bmesh
    from mathutils.geometry import convex_hull_2d
    C = np.array([v.co[:] for v in cap.data.vertices]); C = C[C[:, 2] > z0 - .01]
    hull = C[convex_hull_2d([tuple(p[:2]) for p in C])][:, :2]
    def inside(P):
        x, y = P[:, 0:1], P[:, 1:2]; x1, y1 = hull[:, 0], hull[:, 1]; x2, y2 = np.roll(x1, -1), np.roll(y1, -1)
        c = ((y1 > y) != (y2 > y)) & (x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-12) + x1)
        return c.sum(1) % 2 == 1
    me = curls.data; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    base = bm.verts.layers.shape['Basis']
    P = np.array([v[base][:] for v in bm.verts]); bad = (P[:, 2] > z0) & ~inside(P)
    if opt.get('clipmode', 'pull') == 'delete':
        kill = [f for f in bm.faces if any(bad[v.index] for v in f.verts)]
        bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(me); bm.free()
        print('CLIPCAP removed', len(kill), 'faces;', int(bad.sum()), 'verts outside the cap above', z0, flush=True); return
    # pull: scale poking verts' xy towards the cap centre until 3 mm inside the outline, with a 1-ring falloff (no holes)
    ctr = hull.mean(0); Q = P.copy(); idx = np.where(bad)[0]
    for i in idx:
        for k in range(60):
            q = ctr + (Q[i, :2] - ctr) * (1 - .01 * (k + 1)); 
            if inside(np.array([[q[0], q[1]]])) [0] and inside(np.array([ctr + (q - ctr) * 1.03]))[0]: break
        Q[i, :2] = q
    for v in bm.verts:
        if bad[v.index]: v[base] = (*Q[v.index, :2], P[v.index, 2]); v.co = v[base]
    bm.to_mesh(me); bm.free()
    print('CLIPCAP pulled', int(bad.sum()), 'verts inside the cap outline above', z0, flush=True)

if 'skintex' in opt:
    mt = bpy.data.materials['JadeSkinPaint']; nd = next(n for n in mt.node_tree.nodes if n.type == 'TEX_IMAGE')
    im = bpy.data.images.load(str(root / f"build/{opt['skintex']}_tex_final.png")); im.pack(); nd.image = im
    print('SKINTEX', opt['skintex'], flush=True)
def _capdrop(cap, mm):
    me = cap.data; kb = me.shape_keys.key_blocks['Basis']
    P = np.array([d.co[:] for d in kb.data])
    # rim height per azimuth sector (the back rim sits higher than the front brim)
    c = P[:, :2].mean(0); th = np.arctan2(P[:, 1] - c[1], P[:, 0] - c[0]); sec = ((th + np.pi) / (2 * np.pi) * 48).astype(int) % 48
    zr = np.array([P[sec == k, 2].min() if (sec == k).any() else P[:, 2].min() for k in range(48)])
    zr = (zr + np.roll(zr, 1) + np.roll(zr, -1)) / 3; z0 = zr[sec]
    wz = np.clip(1 - (P[:, 2] - z0) / float(opt.get('dropz', .03)), 0, 1) ** 2
    wy = np.clip((P[:, 1] - float(opt.get('dropy0', -.04))) / .08, 0, 1); wy = wy * wy * (3 - 2 * wy)
    P[:, 2] -= mm / 1000 * wz * wy
    for i, d in enumerate(kb.data): d.co = P[i]
    for i, v in enumerate(me.vertices): v.co = P[i]
    print('CAPDROP', mm, 'mm; verts moved', int((wz * wy > .01).sum()), flush=True)

if 'eyetex' in opt:
    mt = bpy.data.materials['JadeEyePaint']; nd = next(n for n in mt.node_tree.nodes if n.type == 'TEX_IMAGE')
    im = bpy.data.images.load(str(root / opt['eyetex'])); im.pack(); nd.image = im; print('EYETEX', opt['eyetex'], flush=True)
for key, mname in (('nosetex', 'JadeSkinPaint_Nose'), ('liptex', 'JadeSkinPaint_Lip')):
    if key in opt:
        mt = bpy.data.materials[mname]; nd = next(n for n in mt.node_tree.nodes if n.type == 'TEX_IMAGE')
        im = bpy.data.images.load(str(root / opt[key])); im.pack(); nd.image = im; print('TILETEX', key, opt[key], flush=True)
objs = install() if opt.get('nohair') != '1' else ()
for ob in objs:
    if ob.name == 'CharlieCurls' and 'sliver' in opt: _slivers(ob, float(opt['sliver']))
    if ob.name == 'CharlieCurls' and 'clipcap' in opt: _clipcap(ob, bpy.data.objects['CharlieCap'], float(opt['clipcap']))
    if ob.name == 'CharlieCap' and 'capdrop' in opt: _capdrop(ob, float(opt['capdrop']))
    if ob.name == 'CharlieCurls' and 'temple' in opt:
        zt, k, y0 = map(float, opt['temple'].split(',')); kb = ob.data.shape_keys.key_blocks['Basis']
        P = np.array([d.co[:] for d in kb.data]); vis = np.linalg.norm(P - P.mean(0), axis=1) > .02
        wy = np.clip((y0 - P[:, 1]) / .015, 0, 1); wy = wy * wy * (3 - 2 * wy)
        wx = np.clip((np.abs(P[:, 0]) - .05) / .01, 0, 1)
        dz = P[:, 2] - zt; below = np.where(dz < 0, dz, 0) + np.where((dz >= 0) & (dz < .008), 0, 0)
        w = wy * wx * vis
        P[:, 2] = P[:, 2] + w * (below * k - below)
        for i, d in enumerate(kb.data): d.co = P[i]
        for i, v in enumerate(ob.data.vertices): v.co = P[i]
        print('TEMPLE', opt['temple'], 'verts moved', int(((w > .01) & (dz < 0)).sum()), flush=True)
    if ob.name == 'CharlieCurls' and 'curlmat' in opt:
        for mt in ob.data.materials: mt.name = opt['curlmat'] + mt.name
    if ob.name == 'CharlieCap' and 'captilt' in opt:
        a, dzm = map(float, opt['captilt'].split(',')); a = np.deg2rad(a); kb = ob.data.shape_keys.key_blocks['Basis']
        P = np.array([d.co[:] for d in kb.data]); yc = P[:, 1].max(); zc = P[:, 2].min()
        dy, dz = P[:, 1] - yc, P[:, 2] - zc
        Q = P.copy(); Q[:, 1] = yc + dy * np.cos(a) - dz * np.sin(a); Q[:, 2] = zc + dz * np.cos(a) + dy * np.sin(a) + dzm / 1000
        for i, d in enumerate(kb.data): d.co = Q[i]
        for i, v in enumerate(ob.data.vertices): v.co = Q[i]
        print('CAPTILT', opt['captilt'], 'front brim z', round(P[P[:, 1].argmin(), 2], 4), '->', round(Q[P[:, 1].argmin(), 2], 4), flush=True)
    if ob.name == 'CharlieCurls':
        for key, mname in (('fringetex', 'Ringlets'), ('crowntex', 'Crown')):
            if key in opt:
                mt = next(m for m in ob.data.materials if mname in m.name); nd = next(n for n in mt.node_tree.nodes if n.type == 'TEX_IMAGE')
                im = bpy.data.images.load(str(root / opt[key])); im.pack(); nd.image = im; print('CURLTEX', key, opt[key], flush=True)
    if ob.name == 'CharlieCap' and 'captex' in opt:   # replacement cap image (tools/captone.py output)
        mt = ob.data.materials[0]; nd = next(n for n in mt.node_tree.nodes if n.type == 'TEX_IMAGE')
        im = bpy.data.images.load(str(root / opt['captex'])); im.pack(); nd.image = im; print('CAPTEX', opt['captex'], flush=True)
    if ob.name == 'CharlieCap' and 'capmat' in opt: ob.data.materials[0].name = opt['capmat']
if 'scalp' in opt and objs:
    _scalp(bpy.data.objects['Body'], bpy.data.objects['CharlieCurls'], float(opt['scalp']))
for ob in objs:
    r = float(opt.get('curls' if ob.name == 'CharlieCurls' else 'cap', 1))
    if r < 1:
        _decimate_keyed(ob, r)
    print('INSTALLED', ob.name, len(ob.data.polygons), list(ob.data.shape_keys.key_blocks.keys()), flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(root / f'build/{out}.blend'))
bpy.ops.export_scene.gltf(filepath=str(root / f'build/{out}.glb'), export_morph=True, export_morph_normal=False,
                          export_animations=False, export_skins=True, export_def_bones=False)
