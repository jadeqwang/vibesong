# blender -b build/TAG.blend -P tools/mouth20_bl.py -- TAG [key=val] : r20 open mouths, Blender side (after add_xkeys, before jawsub).
# Teeth and Tongue are re-placed BY HAND RULES relative to two lip anchor vertices of Body (build/TAG_mouth20.npz from tools/mouth20.py: U = upper-lip bottom centre,
# Lo = lower-lip top centre), in the Basis and in every key they have:
#   upper teeth (rigid, scaled): closed = edge `hide_up` above the parting and `back0` behind the lip; open keys = edge `show` below the upper lip, `back1` behind it
#   lower teeth: follow the lower lip (jaw), top edge `low` below the lower-lip edge (never drawn in Jade's sing / surprised)
#   tongue: shortened, tip behind the lower lip; open keys tilt it up towards the back so its top fills the lower half of the opening
# uv.x of both = depth behind their front (0..1) for godot/shaders/paint_mouth.gdshader (dark falloff into the cavity). Saves the blend and re-exports the glb.
import bpy, bmesh, sys, numpy as np
W = '/home/jade/Documents/vibesong/work/jade_r15'; av = sys.argv[sys.argv.index('--') + 1:]; TAG = av[0]; A = dict(a.split('=') for a in av[1:] if '=' in a)
g = lambda k, d: float(A.get(k, d))
SX, SY, SZ = g('sx', 1.3), g('sy', 1.1), g('sz', 1.35); SHOW = g('show', 0.0055); BACK0, BACK1 = g('back0', 0.009), g('back1', 0.0025); HIDE = g('hide_up', 0.002); LOW = g('low', 0.004)
TL, TT, TK = g('tlen', 0.5), g('tthick', 0.32), g('ttilt', 0.45); TY0, TY1, TZ0, TZ1 = g('ty0', 0.014), g('ty1', 0.011), g('tz0', 0.006), g('tz1', 0.0005)
anc = np.load(f'{W}/build/{TAG}_mouth20.npz'); iU, iL = int(anc['U']), int(anc['Lo'])
body = bpy.data.objects['Body']; bk = body.data.shape_keys.key_blocks
def bpos(k, i): return np.array(bk[k].data[i].co[:]) if k in bk else np.array(bk[0].data[i].co[:])
OPEN = {'x_sing': g('osing', 1.0), 'x_surprised': g('osurp', 1.0), 'u_mouth-open': 1.0}   # how far the 'shown' pose is used per key
def islands(me):
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); seen = set(); out = []
    for v in bm.verts:
        if v.index in seen: continue
        st = [v]; comp = []
        while st:
            x = st.pop()
            if x.index in seen: continue
            seen.add(x.index); comp.append(x.index); st += [e.other_vert(x) for e in x.link_edges if e.other_vert(x).index not in seen]
        out.append(np.array(comp))
    bm.free(); return out
def setuv(me, u):
    uv = np.zeros(len(me.loops) * 2); lv = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', lv); uv = np.stack([u[lv], np.full(len(lv), 0.5)], 1); me.uv_layers[0].data.foreach_set('uv', uv.reshape(-1))
if A.get('lib'): exec(open(f'{W}/tools/mouth23_lib.py').read()); sys.exit(0)   # r22 open mouths (arg lib=PATH.blend; unset = m5): CC0 library teeth / gums / tongue instead of the MakeHuman ones
# ---------------- teeth
o = bpy.data.objects['Teeth']; me = o.data; kbs = me.shape_keys.key_blocks; n = len(me.vertices); P = np.zeros(n * 3); kbs[0].data.foreach_get('co', P); P = P.reshape(-1, 3)
parts = islands(me); thr = 0.0   # MakeHuman teeth: upper teeth = 16 islands of 54-63 verts + the 968-vert gum; lower teeth 21-44 verts + small gum pieces (z does not separate them: curved arches)
isup = lambda c: 50 <= len(c) <= 70 or len(c) > 500
up = np.zeros(n, bool)
for c in parts: up[c] = isup(c)
inc = [c for c in parts if 50 <= len(c) <= 70 and abs(P[c, 0].mean()) < 0.005]; iv = np.concatenate(inc)
C0u = np.array([0.0, P[iv, 1].min(), P[iv, 2].min()])
linc = [c for c in parts if 20 <= len(c) < 50 and abs(P[c, 0].mean()) < 0.005]; lv_ = np.concatenate(linc)
C0l = np.array([0.0, P[lv_, 1].min(), P[lv_, 2].max()])
print('MOUTH20BL teeth parts', len(parts), 'upper verts', int(up.sum()), 'thr', round(float(thr), 4), 'C0u', C0u.round(4), 'C0l', C0l.round(4))
S = np.array([SX, SY, SZ])
def teeth(k, a):
    U, L = bpos(k, iU), bpos(k, iL); out = np.zeros_like(P)
    Cu = np.array([0.0, U[1] + BACK0 + (BACK1 - BACK0) * a, U[2] + HIDE + (-SHOW - HIDE) * a]); Cl = np.array([0.0, L[1] + g('lback', 0.016), L[2] - LOW])
    out[up] = Cu + S * (P[up] - C0u); out[~up] = Cl + S * g('lscale', 0.6) * (P[~up] - C0l); return out   # lower teeth small + tucked: full size, the lower gum arch cut through the chin groove (dark V under the lip)
TFLAT, TGAP, TRISE = g('tflat', 0.0), g('tgap', 1.0), g('trise', 0.0015)   # r21 mouth (default off): every upper tooth's edge on one smile curve (MakeHuman canines hang lower = fangs), teeth widened to close the black gaps
_teeth0 = teeth
def teeth(k, a):
    out = _teeth0(k, a)
    if TFLAT <= 0 and TGAP == 1.0: return out
    U = bpos(k, iU); zin = min(out[c, 2].min() for c in inc)
    for c in parts:
        if not (50 <= len(c) <= 70): continue
        cx = out[c, 0].mean()
        if TGAP != 1.0: out[c, 0] = cx + (out[c, 0] - cx) * TGAP; cy = out[c, 1].mean(); out[c, 1] = cy + (out[c, 1] - cy) * (1 + 0.5 * (TGAP - 1))
        if TFLAT > 0: out[c, 2] += TFLAT * ((zin + TRISE * (cx / 0.02) ** 2) - out[c, 2].min())
    return out
B0 = teeth('Basis', 0.0)
for kb in kbs: kb.data.foreach_set('co', (B0 if kb == kbs[0] else teeth(kb.name, OPEN.get(kb.name, 0.0))).reshape(-1))
me.vertices.foreach_set('co', B0.reshape(-1)); yf = B0[up, 1].min(); setuv(me, np.clip((B0[:, 1] - yf) / g('tdepth', 0.022), 0, 1)); me.update()
# ---------------- tongue
o = bpy.data.objects['Tongue']; me = o.data; kbs = me.shape_keys.key_blocks; n = len(me.vertices); P = np.zeros(n * 3); kbs[0].data.foreach_get('co', P); P = P.reshape(-1, 3)
y0 = P[:, 1].min(); z0 = P[P[:, 1] < y0 + 0.008, 2].max(); T0 = np.array([0.0, y0, z0])
def tongue(k, a):
    L = bpos(k, iL); C = np.array([0.0, L[1] + TY0 + (TY1 - TY0) * a, L[2] - TZ0 + (TZ0 - TZ1) * a]); q = P - T0
    return C + np.stack([q[:, 0] * g('twide', 1.7), q[:, 1] * TL, q[:, 2] * TT + TK * a * q[:, 1] * TL], 1)
TROUND = g('tround', 0.0)   # r21 mouth (default off): the tongue was a flat slab: round tip outline, domed top with drooping edges, median groove; uv.y = across (shader groove shade)
_tongue0 = tongue; _q = P - T0; _hw = np.abs(_q[:, 0]).max() + 1e-9; _top = _q[:, 2] > np.median(_q[:, 2]); _xn = _q[:, 0] / _hw
def tongue(k, a):
    out = _tongue0(k, a)
    if TROUND <= 0: return out
    Y = _q[:, 1] * TL; t_ = np.clip(Y / g('ttipr', 0.010), 0, 1); sx = np.maximum(np.sqrt(t_ * (2 - t_)), 0.3); cx = 0.0
    out[:, 0] = cx + (out[:, 0] - cx) * (1 + TROUND * (sx - 1))
    out[:, 2] += TROUND * (np.where(_top, g('tdome', 0.0025) * (1 - _xn ** 2), 0.0) - g('tdroop', 0.0018) * _xn ** 2 - np.where(_top, g('tgroove', 0.0008) * np.exp(-(_q[:, 0] * g('twide', 1.7) / 0.002) ** 2) * np.clip(Y / 0.006, 0, 1), 0.0))
    return out
B0 = tongue('Basis', 0.0)
for kb in kbs: kb.data.foreach_set('co', (B0 if kb == kbs[0] else tongue(kb.name, OPEN.get(kb.name, 0.0))).reshape(-1))
me.vertices.foreach_set('co', B0.reshape(-1)); setuv(me, np.clip((B0[:, 1] - B0[:, 1].min()) / g('gdepth', 0.03), 0, 1)); me.update()
if TROUND > 0:
    uvl = np.zeros(len(me.loops) * 2); me.uv_layers[0].data.foreach_get('uv', uvl); uvl = uvl.reshape(-1, 2); lv2 = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', lv2); uvl[:, 1] = 0.5 + 0.5 * _xn[lv2]; me.uv_layers[0].data.foreach_set('uv', uvl.reshape(-1)); me.update()
print('MOUTH20BL tongue tip', T0.round(4), 'len mm', round(float(np.ptp(B0[:, 1]) * 1000), 1))
bpy.ops.wm.save_mainfile()
for ob in bpy.data.objects: ob.select_set(ob.type in ('MESH', 'ARMATURE'))
bpy.ops.export_scene.gltf(filepath=f'{W}/build/{TAG}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_morph=True, export_morph_normal=False, export_skins=True, export_animations=False, export_def_bones=False, export_image_format='AUTO')
print('MOUTH20BL', TAG, 'done')
