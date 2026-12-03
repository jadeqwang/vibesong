"""proto_build.py -- blender -b --offline-mode -P proto_build.py -- jade.glb out.blend [cfg.json]
Route-1 prototype ("wrap a clean CC0 game head onto the approved head"), CPU only, no network, $0:
  1. MakeHuman base mesh (MPFB2, CC0) young adult, cute-ified with its own shape targets (bigger eyes, rounder younger head,
     smaller nose/mouth), separate eyeball / eyebrow / eyelash meshes, CC0 expression-unit shape keys (blink, mouth open,
     smile, brows) on the clean head.
  2. Fit to Jade's head: per-axis scale + offset from landmarks measured on her glTF (painted eye centres from dark texels,
     chin), then a weighted nearest-surface shrinkwrap of cheeks/jaw/forehead onto her surface (features left free).
  3. Jade's own face-skin triangles are removed from a COPY of her mesh (skin-coloured texels in front of the ears); her hair,
     locks, bun and pencils stay. Nothing is written back to the character files.
Writes out.blend (+ out.json with landmarks)."""
import bpy, bmesh, sys, os, json, math, mathutils, addon_utils
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT = a[0], a[1]
CFG = json.load(open(a[2])) if len(a) > 2 else {}
addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
from bl_ext.user_default.mpfb.services import HumanService, TargetService
MPFBU = os.path.expanduser('~/.config/blender/4.5/extensions/.user/user_default/mpfb/data')
MPFBS = os.path.expanduser('~/.config/blender/4.5/extensions/user_default/mpfb/data')
V = mathutils.Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
# ---------------- 1. MakeHuman head
mac = TargetService.get_default_macro_info_dict()
mac.update(gender=0.0, age=0.42, weight=0.45, muscle=0.35, proportions=0.5, height=0.5,
           race={"asian": 1.0, "caucasian": 0.0, "african": 0.0})
base = HumanService.create_human(macro_detail_dict=mac, scale=0.1, feet_on_ground=True)
CUTE = CFG.get('cute', {
    'l-eye-scale-incr': 1.0, 'r-eye-scale-incr': 1.0, 'l-eye-height2-incr': 0.5, 'r-eye-height2-incr': 0.5,
    'head-round': 0.6, 'head-age-decr': 0.8, 'head-fat-incr': 0.3, 'chin-prominent-decr': 0.4, 'chin-width-decr': 0.2,
    'nose-scale-horiz-decr': 0.5, 'nose-scale-vert-decr': 0.6, 'nose-scale-depth-decr': 0.5, 'nose-point-width-decr': 0.5,
    'mouth-scale-horiz-decr': 0.35, 'mouth-lowerlip-volume-incr': 0.2, 'l-eye-bag-decr': 0.8, 'r-eye-bag-decr': 0.8})
for name, w in CUTE.items():
    p = TargetService.target_full_path(name)
    if p is None: print('MISSING target', name); continue
    TargetService.load_target(base, p, weight=w, name=name)
TargetService.bake_targets(base)
for typ, f in [('Eyes', 'eyes/high-poly/high-poly.mhclo'), ('Eyebrows', CFG.get('brows', 'eyebrows/eyebrow010/eyebrow010.mhclo')),
               ('Eyelashes', CFG.get('lashes', 'eyelashes/eyelashes04/eyelashes04.mhclo'))]:
    HumanService.add_mhclo_asset(os.path.join(MPFBU, f), base, asset_type=typ, subdiv_levels=0, material_type='MAKESKIN',
                                 set_up_rigging=False, interpolate_weights=False, import_weights=False)
parts = [o for o in bpy.data.objects if o.type == 'MESH' and o is not base]
print('PARTS', [o.name for o in parts])
# expression units (CC0, asian set) as shape keys on the clean head
UNITS = CFG.get('units', ['eye-left-closure', 'eye-right-closure', 'mouth-open', 'mouth-corner-puller', 'mouth-pursing',
                          'eyebrows-left-inner-up', 'eyebrows-right-inner-up', 'eyebrows-left-up', 'eyebrows-right-up',
                          'eye-left-slit', 'eye-right-slit', 'mouth-elevation'])
for u in UNITS:
    TargetService.load_target(base, os.path.join(MPFBS, 'targets/expression/units/asian', u + '.target.gz'), weight=0.0, name='x_' + u)
# brows/lashes/eyes follow the face shape keys through a Surface Deform bound in rest
for o in parts:
    if 'eye' in o.name.lower() and 'lash' not in o.name.lower() and 'brow' not in o.name.lower():
        continue  # eyeballs stay rigid (they rotate; lids close over them)
    o.modifiers.clear(); m = o.modifiers.new('sd', 'SURFACE_DEFORM'); m.target = base
    bpy.context.view_layer.objects.active = o
    with bpy.context.temp_override(object=o, active_object=o):
        bpy.ops.object.surfacedeform_bind(modifier='sd')

# ---------------- landmarks on the MakeHuman head (evaluated basis)
def vg_centroid(obj, gname):
    gi = obj.vertex_groups[gname].index; ps = [obj.matrix_world @ v.co for v in obj.data.vertices if any(g.group == gi and g.weight > .5 for g in v.groups)]
    return sum(ps, V()) / len(ps)
mh_le, mh_re = vg_centroid(base, 'joint-l-eye'), vg_centroid(base, 'joint-r-eye')
bodyg = base.vertex_groups['body'].index
mhv = [(base.matrix_world @ v.co) for v in base.data.vertices if any(g.group == bodyg for g in v.groups)]
eyez = (mh_le.z + mh_re.z) / 2
front = [p for p in mhv if abs(p.x) < 0.004 and p.z < eyez and p.z > eyez - 0.16]
mh_chin = min((p for p in front if p.y < mh_le.y + 0.02), key=lambda p: p.z + 0.0 * p.y)
# chin = lowest midline point still in front of the throat: take min z among verts whose y is within 1.5 cm of the frontmost
yf = min(p.y for p in front if p.z < eyez - 0.06)
chinc = [p for p in front if p.y < yf + 0.015 and p.z < eyez - 0.06]
mh_chin = min(chinc, key=lambda p: p.z)
mh_eye_sep = abs(mh_le.x - mh_re.x)
print('MH eyes', tuple(mh_le), tuple(mh_re), 'chin', tuple(mh_chin))

# ---------------- 2. Jade landmarks
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=SRC)
for o in set(bpy.data.objects) - before:
    if o.type == 'MESH' and o.name.startswith('Icosphere'): bpy.data.objects.remove(o)
jade = [o for o in set(bpy.data.objects) - before if o.type == 'MESH' and o.name in bpy.data.objects][0]
jade.name = 'jade_body'
img = [i for i in bpy.data.images if i.size[0] >= 4096][0]
W, H = img.size
px = np.empty(W * H * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(H, W, 4)
bm = bmesh.new(); bm.from_mesh(jade.data); uvl = bm.loops.layers.uv.active; bm.faces.ensure_lookup_table()
def texel(f):
    u = sum((l[uvl].uv for l in f.loops), V((0, 0))) / len(f.loops)
    x = min(W - 1, max(0, int(u.x * W))); y = min(H - 1, max(0, int(u.y * H)))
    return px[y, x, :3]
J = []
for f in bm.faces:
    c = f.calc_center_median()
    if 1.32 < c.z < 1.56 and c.y < -0.02 and abs(c.x) < 0.10 and f.material_index == 0:
        J.append((f.index, c.copy(), texel(f), f.calc_area()))
lum = lambda t: 0.3 * t[0] + 0.59 * t[1] + 0.11 * t[2]
def is_skin(t):  # close to the median face skin colour (linear values)
    return np.linalg.norm(np.array(t) - skin_med) < 0.12 and t[0] > t[2]
# painted eyes: dark texels on the face front, eye band
# frontmost face per 2 mm (x,z) cell = what a front camera sees (hair locks hanging beside the face are behind the face front
# only partly, so the eye search is limited to the face's own width CFG eye_xmax)
cell = {}
for rec in J:
    c = rec[1]; k = (round(c.x / 0.002), round(c.z / 0.002))
    if k not in cell or c.y < cell[k][1].y: cell[k] = rec
JF = list(cell.values())
EZ = CFG.get('eye_z', [1.405, 1.445]); EX = CFG.get('eye_xmax', 0.052)
MX = CFG.get('mid_x', 0.0067)
dark = [(c, ar) for _, c, t, ar in JF if lum(t) < CFG.get('eye_lum', 0.12) and 0.012 < abs(c.x - MX) < EX and EZ[0] < c.z < EZ[1]]
print('dark cells', len(dark))
def wc(pts):
    s = sum((c * ar for c, ar in pts), V()); return s / sum(ar for _, ar in pts)
j_le = wc([p for p in dark if p[0].x > MX]); j_re = wc([p for p in dark if p[0].x < MX])
# chin: lowest skin face on the midline in front
ez = (j_le.z + j_re.z) / 2
skin = [t for _, c, t, _ in JF if 0.015 < abs(c.x - MX) < 0.03 and ez - 0.035 < c.z < ez - 0.018]
skin_med = np.median(np.array(skin), axis=0)
midc = [c for _, c, t, _ in JF if abs(c.x - MX) < 0.004 and ez - 0.12 < c.z < ez - 0.02]
yfj = min(c.y for c in midc if c.z < ez - 0.05)
j_chin = min((c for c in midc if c.y < yfj + 0.015), key=lambda c: c.z)
j_front = min(c.y for _, c, t, _ in JF if abs(c.x - MX) < 0.01 and is_skin(t) and j_chin.z < c.z < j_le.z)
if 'landmarks' in CFG:   # measured by hand on the albedo front render (proto); y kept from the mesh search
    L = CFG['landmarks']; j_le = V((L['le'][0], j_le.y, L['le'][1])); j_re = V((L['re'][0], j_re.y, L['re'][1]))
    j_chin = V((L['chin'][0], j_chin.y, L['chin'][1]))
print('JADE eyes', tuple(j_le), tuple(j_re), 'chin', tuple(j_chin), 'front y', j_front, 'skin', skin_med)

# ---------------- 3. fit (v2): global scale from FACE WIDTH (x) and eye->chin (z), then a local landmark warp moves and enlarges
# the eye regions to Jade's wide-set anime eyes (a per-axis fit to the eye spacing alone blew the face up: proto A).
def srgb2lin(c): return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
mh_w = max(abs(p.x) for p in mhv if abs(p.z - (eyez - 0.02)) < 0.004 and p.y < mh_le.y + 0.02)
jw = CFG.get('face_halfw') or max(abs(c.x - MX) for _, c, t, _ in JF if abs(c.z - (ez - 0.02)) < 0.003 and is_skin(t))
sx = jw / mh_w * CFG.get('sx_mul', 1.0)
sz = (ez - j_chin.z) / (eyez - mh_chin.z) * CFG.get('sz_mul', 1.0)
sy = (sx + sz) / 2
S = mathutils.Matrix.Diagonal((sx, sy, sz, 1))
mh_eyec = (mh_le + mh_re) / 2; j_eyec = (j_le + j_re) / 2
mh_front = min(p.y for p in mhv if abs(p.x) < 0.01 and mh_chin.z < p.z < eyez)
T = mathutils.Matrix.Translation(V((MX, 0, ez)) - V((0, 0, (S @ mh_eyec).z)))
M = T @ S
dy = (j_front + CFG.get('front_off', 0.0)) - (M @ V((0, mh_front, 0))).y
M = mathutils.Matrix.Translation((0, dy, 0)) @ M
print('FIT scale', sx, sy, sz, 'dy', dy, 'face halfw jade', jw, 'mh', mh_w)
lash = [o for o in parts if 'lash' in o.name.lower()]
parts = [o for o in parts if o not in lash]
for o in lash: bpy.data.objects.remove(o)
for o in [base] + parts:
    mwo = o.matrix_world.copy(); o.parent = None
    o.data.transform(M @ mwo, shape_keys=True) if o.data.shape_keys else o.data.transform(M @ mwo)
    o.matrix_world = mathutils.Matrix.Identity(4)
    for m_ in list(o.modifiers):
        if m_.type == 'SURFACE_DEFORM': o.modifiers.remove(m_)
eM = {'l': M @ mh_le, 'r': M @ mh_re}; eJ = {'l': V((j_le.x, (M @ mh_le).y, j_le.z)), 'r': V((j_re.x, (M @ mh_re).y, j_re.z))}
K_EYE = CFG.get('eye_k', 1.2); R0 = CFG.get('eye_r0', 0.013); R1 = CFG.get('eye_r1', 0.03)
def warp(p):
    q = p.copy()
    for sd in 'lr':
        d = (p - eM[sd]).length
        g = 1.0 if d < R0 else (0.0 if d > R1 else 0.5 + 0.5 * math.cos(math.pi * (d - R0) / (R1 - R0)))
        if g > 0: q += g * ((eJ[sd] + K_EYE * (p - eM[sd])) - p)
    return q
def warp_obj(o, rigid_side=None):
    if o.data.shape_keys:
        for kb in o.data.shape_keys.key_blocks:
            for d in kb.data: d.co = warp(d.co)
    else:
        for v in o.data.vertices:
            if rigid_side:   # eyeballs: whole ball follows its eye centre
                sd = 'l' if v.co.x > MX else 'r'; v.co = eJ[sd] + K_EYE * (v.co - eM[sd])
            else: v.co = warp(v.co)
warp_obj(base)
for o in parts: warp_obj(o, rigid_side=('high-poly' in o.name))
jm = vg_centroid(base, 'joint-mouth')
print('WARP eyes MH->J', {k: (tuple(round(x, 4) for x in eM[k]), tuple(round(x, 4) for x in eJ[k])) for k in 'lr'})

# delete helper geometry and everything below the neck on the MH head (keeps the shape keys)
keep_z = j_chin.z - CFG.get('neck_keep', 0.05)
bm2 = bmesh.new(); bm2.from_mesh(base.data); bm2.verts.ensure_lookup_table()
dl = bm2.verts.layers.deform.active
hg = base.vertex_groups['HelperGeometry'].index; jg = base.vertex_groups['JointCubes'].index
kill = [v for v in bm2.verts if (hg in v[dl] and v[dl][hg] > .5) or (jg in v[dl] and v[dl][jg] > .5) or v.co.z < keep_z]
bmesh.ops.delete(bm2, geom=kill, context='VERTS'); bm2.to_mesh(base.data); bm2.free()
for o in parts:   # brows follow the expression keys through a Surface Deform bound now (eyeballs stay rigid)
    if 'high-poly' in o.name: continue
    m_ = o.modifiers.new('sd', 'SURFACE_DEFORM'); m_.target = base
    with bpy.context.temp_override(object=o, active_object=o):
        bpy.ops.object.surfacedeform_bind(modifier='sd')

# intact copy of Jade as the wrap target (hidden in renders)
jw_obj = jade.copy(); jw_obj.data = jade.data.copy(); jw_obj.name = 'jade_wrap_target'; bpy.context.scene.collection.objects.link(jw_obj)
jw_obj.hide_render = True; jw_obj.hide_viewport = True
sw = base.vertex_groups.new(name='wrap')
for v in base.data.vertices:
    p = v.co
    d_eye = min((p - eJ['l']).length, (p - eJ['r']).length)
    w = min(1.0, max(0.0, (d_eye - CFG.get('eye_free_r', 0.03)) / 0.012))
    if abs(p.x - MX) < CFG.get('mid_free', 0.032) and j_chin.z - 0.004 < p.z < ez + 0.01:
        w *= max(0.0, min(1.0, (abs(p.x - MX) - CFG.get('mid_free', 0.032) + 0.012) / 0.012))
    if p.y > j_eyec.y + 0.03: w = 0.0
    if w > 0: sw.add([v.index], w * CFG.get('wrap_w', 0.6), 'REPLACE')
m = base.modifiers.new('wrap', 'SHRINKWRAP'); m.target = jw_obj; m.wrap_method = 'NEAREST_SURFACEPOINT'; m.vertex_group = 'wrap'
m.offset = CFG.get('wrap_off', 0.0005)
sm = base.modifiers.new('smooth', 'CORRECTIVE_SMOOTH'); sm.vertex_group = 'wrap'; sm.iterations = 8; sm.factor = 0.5; sm.rest_source = 'ORCO'

# ---------------- 4. Jade copy with the face skin removed
keep_y = j_eyec.y + CFG.get('ear_plane', 0.035)
kill = []
for fi, c, t, _ in J:
    inbox = c.y < keep_y and j_chin.z - 0.004 < c.z < ez + 0.075 and abs(c.x - MX) < 0.085
    eyeband = abs(c.x - MX) < 0.066 and ez - 0.03 < c.z < ez + 0.04 and c.y < j_eyec.y + 0.012
    if inbox and (is_skin(t) or eyeband):
        kill.append(fi)
print('JADE face faces removed', len(kill), 'of', len(J))
bmesh.ops.delete(bm, geom=[bm.faces[i] for i in kill], context='FACES'); bm.to_mesh(jade.data); bm.free()

# ---------------- materials (clean, de-lit: flat albedo, light comes from the scene)
def pmat(name, rgb, rough=0.55):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough; return m
skl = srgb2lin(skin_med)
mskin = pmat('fq_skin', tuple(float(x) for x in skl), 0.6)
mlip = pmat('fq_lip', tuple(float(x) for x in srgb2lin(skin_med * np.array([0.98, 0.80, 0.80]))), 0.5)
mliner = pmat('fq_liner', (0.006, 0.005, 0.006), 0.7)
base.data.materials.clear()
for mm in (mskin, mlip, mliner): base.data.materials.append(mm)
lg = base.vertex_groups['lips'].index
for p in base.data.polygons:
    ws = [next((g.weight for g in base.data.vertices[i].groups if g.group == lg), 0) for i in p.vertices]
    p.material_index = 1 if sum(ws) / len(ws) > 0.5 else 0
# anime upper lash line: faces touching the eye-opening boundary loop (+1 ring), upper half, as a dark material
bm3 = bmesh.new(); bm3.from_mesh(base.data); bm3.verts.ensure_lookup_table(); bm3.faces.ensure_lookup_table()
bnd = set(v.index for v in bm3.verts if v.is_boundary and min((v.co - eJ['l']).length, (v.co - eJ['r']).length) < 0.03)
ring = set(bnd)
for _ in range(CFG.get('liner_rings', 1)):
    ring |= set(n.index for i in list(ring) for e in bm3.verts[i].link_edges for n in e.verts)
nl = 0
for f in bm3.faces:
    if any(v.index in ring for v in f.verts):
        c = f.calc_center_median(); sd = 'l' if c.x > MX else 'r'
        rel = c - eJ[sd]
        if rel.z > CFG.get('liner_zmin', -0.002) or (abs(rel.x) > 0.011 and rel.z > -0.004 and (rel.x > 0) == (sd == 'l')):
            base.data.polygons[f.index].material_index = 2; nl += 1
bm3.free(); print('LINER faces', nl, 'boundary verts', len(bnd))
for o in parts:
    n = o.name.lower()
    for ms in o.material_slots:
        if ms.material is None: continue
        nt = ms.material.node_tree
        bs = [x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED']
        if 'brow' in n:
            for b in bs:
                b.inputs['Base Color'].default_value = (0.010, 0.008, 0.010, 1)
                if b.inputs['Base Color'].links: nt.links.remove(b.inputs['Base Color'].links[0])
        if 'high-poly' in n:
            for x in nt.nodes:
                if x.type == 'TEX_IMAGE' and x.image and 'eye' in x.image.name.lower() and 'normal' not in x.image.name.lower():
                    x.image = bpy.data.images.load(CFG.get('eye_tex', os.path.abspath('anime_eye.png')))
            for b in bs: b.inputs['Roughness'].default_value = 0.15
# mouth bag: dark sphere behind the lips so an open mouth is not a hole into the head
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(MX, jm.y + 0.016, jm.z))
bag = bpy.context.active_object; bag.name = 'mouth_bag'; bag.scale = (0.018 * sx, 0.016, 0.014)
bag.data.materials.append(pmat('fq_mouth', (0.09, 0.02, 0.025), 0.8))
json.dump({'jade': {'le': list(j_le), 're': list(j_re), 'chin': list(j_chin), 'front_y': j_front, 'skin_srgb': skin_med.tolist()},
           'fit': {'sx': sx, 'sy': sy, 'sz': sz, 'eye_k': K_EYE}, 'units': UNITS, 'cute': CUTE},
          open(os.path.splitext(OUT)[0] + '.json', 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=OUT); print('SAVED', OUT)
