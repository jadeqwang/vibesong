# blender -b build/TAG.blend -P tools/sock24.py -- TAG [k=v ...] : r23 open mouths (env O24=1 in build24; unset = n5, the step is not run).
# Run AFTER tools/lipsub23.py, BEFORE tools/export_base.py. Saves the blend and re-exports the glb.
#  sockn=1   mouth bag (sock + inner-lip gum sheet = every Body vertex all of whose corners sample the 'inner' swatch ramp): ONE constant custom normal (face forward).
#            Why: the bag's normals are the closed-mouth rest normals (folded sheet, no morph normals in the glb), so the fitted SH light shades every big sock triangle
#            differently = the 'faceted dark cavity'. With one normal the cavity shade is the swatch ramp only (depth by ring), smooth in every pose and view.
#  toothuv=1 library teeth: Godot UV.y = 0.4 + 0.3 * s, s = -1..1 across each tooth along the arch (Blender v = 1 - that): paint_mouth sep_amount
#            darkens the tooth's side edges = drawn separations without geometry gaps.
#  lipmask=1 Body vertex colour attribute 'o24' = (1 - m, 1, 1), m = upper-lip mask from the liprim21 rings (build/TAG_rim21.npz; 0 at ring Z, 1 from ring C inwards; new lipsub
#            vertices by harmonic fill; green = 1 - the same mask on the lower lip, paint_skin o24_low_*): paint_skin o24_lipopen (pose-driven, fed by the viewer from the open-key weights) lifts the upper-lip tone in open poses. White = no effect.
import bpy, bmesh, sys, numpy as np
from mathutils import Vector
W = '/home/jade/Documents/vibesong/work/jade_r15'; a = sys.argv[sys.argv.index('--') + 1:]; TAG = a[0]; Q = dict(x.split('=') for x in a[1:] if '=' in x); g = lambda k, d: float(Q.get(k, d))
def get(coll, attr, k, dt=np.float64):
    x = np.zeros(len(coll) * k, dt); coll.foreach_get(attr, x); return x.reshape(-1, k) if k > 1 else x
body = bpy.data.objects['Body']; me = body.data; n = len(me.vertices)
lv = get(me.loops, 'vertex_index', 1, np.int32)
uv = get(me.uv_layers[0].data, 'uv', 2); sw = (np.abs(uv[:, 1] - 0.05) < 0.012) & (uv[:, 0] > 0.125) & (uv[:, 0] < 0.18)
cnt = np.zeros(n); np.add.at(cnt, lv, 1.0); ins = np.zeros(n); np.add.at(ins, lv, sw.astype(float)); SOCK = (ins == cnt) & (cnt > 0); sock = SOCK
if g('sockn', 1) > 0:
    ln = get(me.corner_normals, 'vector', 3); nc = np.zeros((n, 3)); np.add.at(nc, lv, ln); nc /= np.maximum(np.linalg.norm(nc, axis=1, keepdims=True), 1e-9)
    N0 = np.array([0.0, -np.cos(np.radians(g('sockpitch', 0.0))), np.sin(np.radians(g('sockpitch', 0.0)))]); nc[sock] = N0   # Blender: face forward = -y
    me.normals_split_custom_set_from_vertices([Vector(x) for x in nc]); me.update(); print('SOCK24 sock verts', int(sock.sum()), 'normal', N0.round(3))
if g('lipmask', 1) > 0:
    R = np.load(f'{W}/build/{TAG}_rim21.npz'); HL, OUT, INN = R['HL'], R['OUT'], R['INN']; SEQ = np.concatenate([OUT[:, ::-1], HL[:, None], INN], 1)   # per column: Z A B C D E F G H I J ...
    kb = me.shape_keys.key_blocks; P0 = get(kb[0].data, 'co', 3); cl, cr = int(np.argmin(P0[HL, 0])), int(np.argmax(P0[HL, 0])); xa, za, xb, zb = P0[HL[cl], 0], P0[HL[cl], 2], P0[HL[cr], 0], P0[HL[cr], 2]
    zline = za + (zb - za) * (P0[SEQ[:, 1], 0] - xa) / (xb - xa); upc = P0[SEQ[:, 1], 2] > zline   # upper-lip columns: outer loop A above the corner-to-corner line (A above H called 5 lower columns beside the corners 'upper')
    ctap = np.clip(np.minimum(np.abs(P0[HL, 0] - xa), np.abs(P0[HL, 0] - xb)) / g('masktaper', 0.004), 0, 1)   # both masks fade to 0 over 4 mm at the corners
    r1 = g('maskr1', 3.0); xw = g('maskx', 0.0)   # rings: full from r1 inwards
    m = np.full(n, -1.0); known = np.zeros(n, bool)
    for c in range(len(HL)):
        for r in range(SEQ.shape[1]):
            v = SEQ[c, r]; val = float(np.clip(r / r1, 0, 1)) * float(ctap[c]); val = val if upc[c] else -val   # lower lip: negative, split after the fill
            m[v] = (val if abs(val) > abs(m[v]) else m[v]) if known[v] else val; known[v] = True
    # not on the rim grid: 0, except the vertices within 2 edges of the grid that are not bag vertices (= lipsub23 cuts inside the strips + the skin ring outside Z): harmonic fill
    ed = get(me.edges, 'vertices', 2, np.int32); zone = np.zeros(n, bool); zone[SEQ.reshape(-1)] = True
    for _ in range(2): nb = np.zeros(n, bool); nb[ed[zone[ed[:, 0]], 1]] = True; nb[ed[zone[ed[:, 1]], 0]] = True; zone |= nb
    m[~known] = 0.0; isnew = ~known & zone & ~SOCK
    for _ in range(60):
        s = np.zeros(n); k_ = np.zeros(n); np.add.at(s, ed[:, 0], m[ed[:, 1]]); np.add.at(s, ed[:, 1], m[ed[:, 0]]); np.add.at(k_, ed[:, 0], 1.0); np.add.at(k_, ed[:, 1], 1.0); m[isnew] = (s / np.maximum(k_, 1))[isnew]
    mlow = np.clip(-m, 0, 1); m = np.clip(m, 0, 1)
    if 'o24' in me.color_attributes: me.color_attributes.remove(me.color_attributes['o24'])
    ca = me.color_attributes.new('o24', 'FLOAT_COLOR', 'POINT'); col = np.ones((n, 4), np.float32); col[:, 0] = 1.0 - m; col[:, 1] = 1.0 - mlow; ca.data.foreach_set('color', col.reshape(-1)); me.color_attributes.active_color = ca; me.color_attributes.render_color_index = list(me.color_attributes).index(ca)
    print('SOCK24 lip mask: upper columns', int(upc.sum()), 'of', len(HL), 'grid verts', int(known.sum()), 'new verts filled', int(isnew.sum()), 'mask > .5', int((m > 0.5).sum()))
if g('toothuv', 1) > 0:
    o = bpy.data.objects['Teeth']; mt = o.data; nt = len(mt.vertices); P = get(mt.vertices, 'co', 3); uvt = get(mt.uv_layers[0].data, 'uv', 2); lvt = get(mt.loops, 'vertex_index', 1, np.int32)
    vy = np.zeros(nt); vy[lvt] = uvt[:, 1]; bm = bmesh.new(); bm.from_mesh(mt); bm.verts.ensure_lookup_table(); seen = np.zeros(nt, bool); s_ = np.zeros(nt); nteeth = 0
    comps = []
    for v in bm.verts:
        if seen[v.index]: continue
        st = [v]; comp = []
        while st:
            x = st.pop()
            if seen[x.index]: continue
            seen[x.index] = True; comp.append(x.index); st += [e.other_vert(x) for e in x.link_edges if not seen[e.other_vert(x).index]]
        comps.append(np.array(comp))
    bm.free(); teeth = [c for c in comps if vy[c].max() < 0.75]; ctr = np.array([P[c].mean(0) for c in teeth]); zmid = np.median(ctr[:, 2])
    for up in (True, False):
        idx = [i for i in range(len(teeth)) if (ctr[i, 2] > zmid) == up]
        if not idx: continue
        ac = ctr[idx].mean(0); ac[1] = ctr[idx, 1].max()   # arch centre: behind the molars, on the midline
        for i in idx:
            c = teeth[i]; rad = ctr[i, :2] - np.array([0.0, ac[1]]); t2 = np.array([-rad[1], rad[0]]); t2 /= (np.linalg.norm(t2) + 1e-9); q = (P[c, :2] - ctr[i, :2]) @ t2; q -= 0.5 * (q.max() + q.min()); s_[c] = q / (np.abs(q).max() + 1e-9); nteeth += 1
    tooth = np.zeros(nt, bool); tooth[np.concatenate(teeth)] = True; uvt[tooth[lvt], 1] = 0.6 - 0.3 * s_[lvt][tooth[lvt]]   # Blender v; the glb / Godot UV.y = 1 - v = 0.4 + 0.3 s
    if g('gumfix', 0) > 0: uvt[~tooth[lvt], 1] = 0.0   # gums: Godot UV.y = 1 (the r22 value, Blender v = 1, reads UV.y = 0 in Godot: gum_col never applied)
    if g('toothflat', 1) > 0:   # uv.x (depth for the paint_mouth falloff) = ONE value per tooth (its front face): side teeth go darker as wholes; per-vertex depth shaded every tooth's side faces into dark gaps
        ux = np.zeros(nt); ux[lvt] = uvt[:, 0]
        for c in teeth: ux[c] = np.percentile(ux[c], 10)
        uvt[tooth[lvt], 0] = ux[lvt][tooth[lvt]]
    mt.uv_layers[0].data.foreach_set('uv', uvt.reshape(-1)); mt.update(); print('SOCK24 tooth uv: teeth', nteeth, 'gum comps', len(comps) - len(teeth))
bpy.ops.wm.save_mainfile()
for ob in bpy.data.objects: ob.select_set(ob.type in ('MESH', 'ARMATURE'))
bpy.ops.export_scene.gltf(filepath=f'{W}/build/{TAG}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_morph=True, export_morph_normal=False, export_skins=True, export_animations=False, export_def_bones=False, export_image_format='AUTO', **({'export_vertex_color': 'ACTIVE', 'export_all_vertex_colors': False} if g('lipmask', 1) > 0 else {}))
print('SOCK24', TAG, 'done')
