"""s04_assemble.py -- blender -b WD/s01_mh.blend -P s04_assemble.py -- CFG.json WD OUT.blend
Assembles the fitted head: fitted vertices (WD/fit), eyeballs (fitted in s03 with their sockets), eyeball texture = front projection of the character's own painted eye (front_char.png),
head UVs = MakeHuman's own head unwrap rescaled to 0-1, skin texture baked (Cycles CPU, selected-to-active) from the
character glb 'body' onto those UVs; where the fit did not snap (back/top of the head, under the hair) the bake is replaced
by the median skin colour. Writes OUT.blend + WD/tex/*.png."""
import bpy, bmesh, sys, os, json, math
import numpy as np
from mathutils import Vector as V, Matrix
a = sys.argv[sys.argv.index('--') + 1:]
CFG = json.load(open(a[0])); WD = os.path.abspath(a[1]); OUT = a[2]; FIT = os.path.join(WD, 'fit')
AS = CFG.get('assemble', {}); TEX = os.path.join(WD, 'tex'); os.makedirs(TEX, exist_ok=True)
head = bpy.data.objects['Head']
for n in ('Head', 'Eyes', 'Teeth', 'Tongue'):
    p = os.path.join(FIT, n + '_V.npy'); o = bpy.data.objects.get(n)
    if o is None or not os.path.exists(p): continue
    if o.data.shape_keys: o.shape_key_clear()
    o.matrix_world.identity(); o.data.vertices.foreach_set('co', np.load(p).astype(np.float32).ravel()); o.data.update()
corr = json.load(open(os.path.join(FIT, 'corr.json')))
# neck crop below the chin (the collar of the body hides the join); keeps an index map for the snap weights
chin_z = corr['J3'][152][2]; zc = chin_z - AS.get('neck_keep', 0.07)
w_all = np.load(os.path.join(FIT, 'snap_w.npy'))
bm = bmesh.new(); bm.from_mesh(head.data)
keep_layer = bm.verts.layers.int.new('orig_idx')
for v in bm.verts: v[keep_layer] = v.index
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < zc], context='VERTS'); bm.to_mesh(head.data); bm.free()
orig = np.array([a.value for a in head.data.attributes['orig_idx'].data])
np.save(os.path.join(WD, 'head_orig_idx.npy'), orig)
print('INFO neck cut z', zc, 'verts', len(head.data.vertices))
cam = json.load(open(os.path.join(WD, 'front_char_cam.json')))
def mat(name, rgb=(0.8, 0.8, 0.8), rough=0.5, img=None, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    if img is not None:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
        if emit:
            nt.links.new(t.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit
    return m

# ---------- eyeballs: split, refit to the rim, front-projected texture
eyes = bpy.data.objects['Eyes']
def split(obj, pred, name):
    new = obj.copy(); new.data = obj.data.copy(); new.name = name; obj.users_collection[0].objects.link(new)
    bm = bmesh.new(); bm.from_mesh(new.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not pred(v.co)], context='VERTS'); bm.to_mesh(new.data); bm.free(); return new
eyeL = split(eyes, lambda c: c.x > 0, 'Eye.L'); eyeR = split(eyes, lambda c: c.x < 0, 'Eye.R'); bpy.data.objects.remove(eyes)
img_char = bpy.data.images.load(os.path.join(WD, 'eye_tex.png') if os.path.exists(os.path.join(WD, 'eye_tex.png')) else os.path.join(WD, 'front_char.png'))
eye_rep = {}
for side, eo in (('L', eyeL), ('R', eyeR)):
    E = np.array([list(v.co) for v in eo.data.vertices]); eye_rep[side] = dict(centre=((E.max(0) + E.min(0)) / 2).round(4).tolist())
    # planar front projection UV
    me = eo.data
    if not me.uv_layers: me.uv_layers.new(name='UVMap')
    uv = me.uv_layers.active.data
    for lp in me.loops:
        p = me.vertices[lp.vertex_index].co
        uv[lp.index].uv = ((p.x - cam['cx']) / cam['ortho'] + 0.5, (p.z - cam['cz']) / cam['ortho'] + 0.5)
    me.materials.clear(); me.materials.append(mat('eye_' + side, rough=0.12, img=img_char, emit=AS.get('eye_emit', 0.15)))
print('EYES', eye_rep)

# ---------- head UVs: MakeHuman unwrap of the head, rescaled to fill 0-1 (aspect kept)
me = head.data; uvl = me.uv_layers.active
UV = np.empty(len(me.loops) * 2); uvl.data.foreach_get('uv', UV); UV = UV.reshape(-1, 2)
lo, hi = UV.min(0), UV.max(0); s = 0.98 / (hi - lo).max(); UV = (UV - lo) * s + 0.01
uvn = me.uv_layers.new(name='face_uv'); uvn.data.foreach_set('uv', UV.ravel()); me.uv_layers.active = uvn
for l in list(me.uv_layers):
    if l.name != 'face_uv': me.uv_layers.remove(l)
me.uv_layers.active = me.uv_layers['face_uv']; me.uv_layers['face_uv'].active_render = True
# texel density: islands to equal density, the face islands (snapped skin) x face_uv_boost, then repack (Blender packer)
def uv_islands(me):
    bm = bmesh.new(); bm.from_mesh(me); uvl = bm.loops.layers.uv.active; bm.faces.ensure_lookup_table()
    par = list(range(len(bm.faces)))
    def f(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for e in bm.edges:
        lf = e.link_faces
        if len(lf) != 2: continue
        a, b = lf
        la = {l.vert.index: l[uvl].uv.copy() for l in a.loops}; lb = {l.vert.index: l[uvl].uv.copy() for l in b.loops}
        if all((la[v.index] - lb[v.index]).length < 1e-6 for v in e.verts): par[f(a.index)] = f(b.index)
    isl = [f(i) for i in range(len(bm.faces))]; bm.free(); return isl
try:
    bpy.context.view_layer.objects.active = head; head.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    # face gets its own island: seams from MH's islands + a seam round the snapped face (mean snap weight > face_seam_w), unwrap
    bpy.ops.uv.seams_from_islands(); bpy.ops.object.mode_set(mode='OBJECT')
    wv0 = w_all[orig]; pf = np.array([np.mean([wv0[i] for i in p_.vertices]) > AS.get('face_seam_w', 0.2) for p_ in me.polygons])
    bmS = bmesh.new(); bmS.from_mesh(me); bmS.faces.ensure_lookup_table(); nseam = 0
    for e in bmS.edges:
        lf = e.link_faces
        if len(lf) == 2 and pf[lf[0].index] != pf[lf[1].index]: e.seam = True; nseam += 1
    bmS.to_mesh(me); bmS.free(); print('INFO face seam edges', nseam)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.unwrap(method='CONFORMAL', margin=0.002); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    wv = w_all[orig]; isl = uv_islands(me); pw = {}
    for p_ in me.polygons: pw.setdefault(isl[p_.index], []).append(np.mean([wv[i] for i in p_.vertices]))
    boost = AS.get('face_uv_boost', 2.5)
    UV = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', UV); UV = UV.reshape(-1, 2)
    for k, ws in pw.items():
        if np.mean(ws) < 0.5: continue
        li = np.array([l for p_ in me.polygons if isl[p_.index] == k for l in p_.loop_indices]); c = UV[li].mean(0)
        UV[li] = c + (UV[li] - c) * boost
    me.uv_layers.active.data.foreach_set('uv', UV.ravel())
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin=0.004); bpy.ops.object.mode_set(mode='OBJECT')
except Exception as e:
    print('INFO uv repack FAILED', repr(e)[:200])
    if bpy.context.object and bpy.context.object.mode != 'OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
    isl, pw = [0], {}
print('INFO uv islands', len(set(isl)), 'boosted', sum(1 for ws in pw.values() if np.mean(ws) >= 0.5))

# ---------- bake skin from the character glb
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=CFG['src_glb'])
new = set(bpy.data.objects) - before
body = [o for o in new if o.type == 'MESH' and o.name == 'body'][0]
for o in new:
    if o is not body: bpy.data.objects.remove(o)
mw = body.matrix_world.copy(); body.parent = None; body.matrix_world = mw
RES = AS.get('tex_res', 2048)
bake_img = bpy.data.images.new('skin_bake', RES, RES, alpha=True); bake_img.generated_color = (0, 0, 0, 0)
mask_img = bpy.data.images.new('snap_mask', RES, RES, alpha=False); mask_img.colorspace_settings.name = 'Non-Color'
sk = mat('skin', img=bake_img, rough=0.55); me.materials.clear(); me.materials.append(sk)
tn = [n for n in sk.node_tree.nodes if n.type == 'TEX_IMAGE'][0]; sk.node_tree.nodes.active = tn
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 4
for o in bpy.data.objects: o.select_set(False)
body.select_set(True); head.select_set(True); bpy.context.view_layer.objects.active = head
bk = sc.render.bake; bk.use_selected_to_active = True; bk.cage_extrusion = AS.get('cage', 0.004)
bk.max_ray_distance = AS.get('ray', 0.010); bk.use_pass_direct = False; bk.use_pass_indirect = False; bk.use_pass_color = True
bk.margin = 8
bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, use_selected_to_active=True)
# snap mask: vertex weights -> colour attribute -> emission bake (no selected-to-active)
w = w_all[orig]
# feature zones (eyes, brows, lips, nose) from the character's MediaPipe points: the paint there is kept as is
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mp_idx import EYE_L, EYE_R, BROW_L, BROW_R, LIP_OUT, NOSE
J3 = np.array(corr['J3']); HVc = np.array([list(v.co) for v in me.vertices])
def zone(ids, r):
    P = J3[ids]; P = P[np.isfinite(P).all(1)]
    d = np.min(np.linalg.norm(HVc[:, None] - P[None], axis=2), axis=1); return np.clip(1.5 - d / r, 0, 1)
def poly_zone(ids, grow):
    # inside the 2D (x,z) polygon of the MP points (brow strip), grown by `grow` m, feathered
    J2c = np.array(corr['J2']); P = J2c[ids]; Q = HVc[:, [0, 2]]; ins = np.zeros(len(Q), bool); n = len(P)
    for i in range(n):
        a_, b_ = P[i], P[(i + 1) % n]
        c_ = ((a_[1] > Q[:, 1]) != (b_[1] > Q[:, 1])) & (Q[:, 0] < (b_[0] - a_[0]) * (Q[:, 1] - a_[1]) / (b_[1] - a_[1] + 1e-12) + a_[0])
        ins ^= c_
    d = np.min(np.linalg.norm(Q[:, None] - P[None], axis=2), axis=1)
    front = HVc[:, 1] < np.nanmax(J3[ids][:, 1]) + 0.01
    return np.where(ins, 1.0, np.clip(1 - d / grow, 0, 1)) * front
feat = np.nan_to_num(np.maximum.reduce([zone(EYE_L + EYE_R, AS.get('eye_zone', 0.006)), poly_zone(BROW_L, AS.get('brow_grow', 0.0015)), poly_zone(BROW_R, AS.get('brow_grow', 0.0015)),
                          zone(LIP_OUT, AS.get('lip_zone', 0.004)), zone(NOSE, AS.get('nose_zone', 0.004))]))
col = np.zeros((len(HVc), 4), np.float32); col[:, 0] = np.clip(w * AS.get('mask_gain', 1.0), 0, 1); col[:, 1] = feat; col[:, 3] = 1
ca = me.color_attributes.new('snapw', 'FLOAT_COLOR', 'POINT')
ca.data.foreach_set('color', col.ravel())
mm = bpy.data.materials.new('maskm'); mm.use_nodes = True; nt = mm.node_tree
at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'snapw'; em = nt.nodes.new('ShaderNodeEmission')
nt.links.new(at.outputs['Color'], em.inputs['Color']); nt.links.new(em.outputs['Emission'], nt.nodes['Material Output'].inputs['Surface'])
ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = mask_img; nt.nodes.active = ti
me.materials[0] = mm
body.select_set(False); bk.use_selected_to_active = False
bpy.ops.object.bake(type='EMIT', use_selected_to_active=False)
me.materials[0] = sk
# raw bake + masks to disk; tools/texclean.py (plain python) composites the clean skin.png the material points at
bake_img.filepath_raw = os.path.join(TEX, 'skin_raw.png'); bake_img.file_format = 'PNG'; bake_img.save()
bake_img.filepath_raw = os.path.join(TEX, 'skin.png'); bake_img.save()
skin = np.array([0.0, 0.0, 0.0])
mask_img.filepath_raw = os.path.join(TEX, 'snap_mask.png'); mask_img.file_format = 'PNG'; mask_img.save()
bpy.data.objects.remove(body)
bpy.data.materials.remove(mm)
# ---------- mouth parts
for n, rgb in (('Teeth', (0.85, 0.83, 0.78)), ('Tongue', (0.55, 0.18, 0.2))):
    o = bpy.data.objects.get(n)
    if o: o.data.materials.clear(); o.data.materials.append(mat(n.lower(), rgb, 0.4))
json.dump({'eyes': eye_rep}, open(os.path.join(WD, 'assemble_report.json'), 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=OUT); print('SAVED', OUT)
