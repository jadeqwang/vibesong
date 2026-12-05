# blender -b build/TAG.blend -P tools/jawsub.py -- TAG [k=v ...] : r19 outline subdivision of the Body mesh (jaw / chin / cheek-side band, and the ears).
# Opus 2026-12-05: copied from work/jade_r15/tools/jawsub.py (Jade r19), only W changed; run with yaw2=30 for Charlie (3/4 at +29.9/-33.9).
# Run AFTER tools/add_xkeys.py (all shape keys exist) and BEFORE tools/export_base.py. Saves build/TAG.blend and re-exports build/TAG.glb like apply_fit.py.
#  Why: the wrapped MakeHuman head has 8-15 mm edges on the cheeks/jaw/ear rim, so the outline is a polygon with visible corners. Moving vertices cannot fix
#  that; the band that forms the outline in the front and +-25 deg views needs more vertices, placed on a curve.
#  How: 1 pick faces: 'jaw' zone = skin faces whose vertex normals are near-perpendicular to some camera direction in yaw +-YAW, pitch +-PITCH (the outline
#         band), inside a z window, in front of the ear, outside the mouth/nose box; 'ear' zone = vertex group 'ears'.
#       2 bmesh.ops.subdivide_edges, LINEAR (smooth=0), all edges of the picked faces: grid fill inside, corner patterns on the neighbours (watertight, no
#         T-junctions). bmesh appends the new vertices (old order kept) and interpolates UVs, bone weights and every shape-key layer.
#       3 curved placement by our own formula, not bmesh's: temporary float vertex layers carry, per OLD vertex, n n^T, (v.n) n (n = geometric vertex normal,
#         lightly smoothed) and the stored custom normal; bmesh interpolates them (bi)linearly to the new vertices, which gives the Phong-tessellation offset
#         d = ALPHA * sum_i w_i ((v_i - p).n_i) n_i without tracking parents. ALPHA 0.5 = the quadratic Bezier through both end tangents (a circular arc to
#         2nd order): passes THROUGH the old vertices, bulges outside the old chords on convex parts, so the outline never shrinks. (ALPHA 1 = classic Phong
#         tessellation, overshoots a circle 2x.) The same d is added to every shape key, so key deltas stay the linear interpolation.
#       4 custom normals set again from vertices: old = what the blend stored (apply_fit's fitted normals), new = normalised interpolation of them.
#  Checks printed: old vertex order/positions/keys unchanged, weights, open-edge count unchanged (no cracks), tri count.
#       5 fairing (fair=iterations, 0 = off): see below. Old vertices move by at most fmax along their normal; the same offset goes to every key.
#       6 outline-neutral (jaw zone) / old-vertex anchor (ears): see below; keeps the silhouette IoU.
# Jade w5 -> w15 (defaults): +5.9k tris; skin IoU front .9868 -> .9850, 3/4 .9754/.9724 -> .9750/.9719. earfair=0 (ears: placement only, outline still
# polygonal): .9859/.9755/.9725. Level 2 (tau2=.05 or ears=2) costs +9k..+18k tris for no visible gain: the corners were in the old vertices, not in the density.
# k=v: fair=30 fmax=.0015 efmax=.001 (fairing caps, m: skin / ear) earfair=1 neutral=1 eanchor=1 aall=0 (1 = old-vertex anchor everywhere instead of neutral)
#      etau=.45 (ear outline band; 1 = every ear face) tau=.25 (level-1 band, |n.c| below it) tau2=0 (level-2 band on the three scored cameras, e.g. .05: +9k tris for no visible gain on Jade; 0 = one level) alpha=.5 ears=1 (ear levels: 0/1/2) jaw=1 z0=1.325 z1=1.47 dbg=0
import bpy, bmesh, sys, os, numpy as np
from mathutils import Vector
W = '/home/jade/Documents/vibesong/work/charlie_r1'; a = sys.argv[sys.argv.index('--') + 1:]; TAG = a[0]
Q = dict(tau=0.25, tau2=0.0, alpha=0.5, ears=1, jaw=1, z0=1.325, z1=1.47, yaw=27.0, pitch=12.0, nsm=1, dbg=0, aall=0, eanchor=1.0, enit=6, eneutral=0.0, efmax=0.001, neutral=1.0, nit=12, etau=0.45, fair=30, flam=0.5, fmu=-0.53, fmax=0.0015, earfair=1, yaw2=23.0, zneck=1.365, yneck=0.035, earalpha=0.5, ybk=0.0)
Q.update({k: float(v) for k, v in (x.split('=') for x in a[1:] if '=' in x)})
body = bpy.data.objects['Body']; me = body.data; n0 = len(me.vertices); kbs = me.shape_keys.key_blocks
if me.get('jawsub'): print('JAWSUB already applied to this blend: nothing done (rebuild from apply_fit first)'); sys.exit(0)
def get(coll, attr, k, dt=np.float64):
    x = np.zeros(len(coll) * k, dt); coll.foreach_get(attr, x); return x.reshape(-1, k) if k > 1 else x
me.calc_loop_triangles(); tris0 = len(me.loop_triangles)
co0 = get(me.vertices, 'co', 3); keys0 = [get(kb.data, 'co', 3) for kb in kbs]
assert np.abs(keys0[0] - co0).max() < 1e-6, 'Basis key differs from the mesh vertices'
lv = get(me.loops, 'vertex_index', 1, np.int32); ln = get(me.corner_normals, 'vector', 3)
nc = np.zeros((n0, 3)); np.add.at(nc, lv, ln); nc /= np.maximum(np.linalg.norm(nc, axis=1, keepdims=True), 1e-9)     # stored custom normal per vertex
ng = get(me.vertex_normals, 'vector', 3)                                                                           # geometric normals
ev = get(me.edges, 'vertices', 2, np.int32)
def open_edges(m):
    c = np.zeros(len(m.edges), np.int32); le = get(m.loops, 'edge_index', 1, np.int32); np.add.at(c, le, 1); return int((c == 1).sum()), int((c > 2).sum())
oe0 = open_edges(me)
for _ in range(int(Q['nsm'])):   # light smoothing of the geometric normals used for placement: fit crumple must not turn into wiggles between the old vertices
    acc = ng.copy() * 2; np.add.at(acc, ev[:, 0], ng[ev[:, 1]]); np.add.at(acc, ev[:, 1], ng[ev[:, 0]]); ng = acc / np.maximum(np.linalg.norm(acc, axis=1, keepdims=True), 1e-9)
# polygon materials of the base topology (the blend has one material after apply_fit): mouth bag / eye bag faces are never subdivided
d0 = np.load(f'{W}/build/r13d_base.npz', allow_pickle=True); mats = list(d0['Body/mats']); pm = np.zeros(len(me.polygons), np.int32); pm[d0['Body/tri_poly']] = d0['Body/tri_mat']
assert len(d0['Body/V']) == n0, 'unexpected Body topology (already subdivided?)'
skin_p = np.isin(pm, [mats.index(m) for m in ('MH_Skin', 'MH_Face') if m in mats])
def gw(name):
    g = body.vertex_groups.get(name); w = np.zeros(len(me.vertices))
    if g is None: return w
    for v in me.vertices:
        for ge in v.groups:
            if ge.group == g.index: w[v.index] = ge.weight
    return w
ear_v = gw('ears') > 0.5
ORG = np.array([0.0, -0.03, 1.42])
def views(primary=False):
    out = []
    for y in np.radians([-Q['yaw2'], 0.0, Q['yaw2']] if primary else np.linspace(-Q['yaw'], Q['yaw'], 13)):
        for p in np.radians([-4.0, 0.0, 4.0] if primary else np.linspace(-Q['pitch'], Q['pitch'], 5)): out.append([np.sin(y) * np.cos(p), -np.cos(y) * np.cos(p), np.sin(p)])
    return np.array(out)
def band(m, tau, primary=False, box=True):
    '''vertex flags of the jaw outline band on mesh m (any subdivision level). primary: only the three scored cameras (front, +-yaw2), for the 2nd level'''
    co = get(m.vertices, 'co', 3); nn = get(m.vertex_normals, 'vector', 3); C = views(primary); g = np.abs(nn @ C.T).min(1)
    # creases (chin front / underside): the vertex normal is nowhere near perpendicular to the camera there, yet the outline runs along the crease.
    # Edge test: the two faces of an edge look to opposite sides of some camera (front-facing / back-facing) = a contour edge of the polygon mesh.
    fn = get(m.polygon_normals, 'vector', 3); le = get(m.loops, 'edge_index', 1, np.int32); pl = get(m.polygons, 'loop_total', 1, np.int32); lp = np.repeat(np.arange(len(pl)), pl)
    o = np.argsort(le, kind='stable'); les = le[o]; lps = lp[o]; two = np.nonzero(les[:-1] == les[1:])[0]; e_ = les[two]; s1 = fn[lps[two]] @ C.T; s2 = fn[lps[two + 1]] @ C.T
    sil = ((s1 * s2) < 0).any(1); evv = get(m.edges, 'vertices', 2, np.int32); g[evv[e_[sil]].reshape(-1)] = -1.0   # -1 marks contour-edge vertices
    if not box: return g < tau, g < 0
    ok = (g < tau) & (co[:, 2] > Q['z0']) & (co[:, 2] < Q['z1']) & (np.abs(co[:, 0]) < 0.12) & (co[:, 1] < Q['ybk'])
    ok &= ~((np.abs(co[:, 0]) < 0.040) & (co[:, 2] > 1.385))          # mouth, lips, nose: not ours
    ok &= ~((co[:, 2] < Q['zneck']) & ((np.abs(co[:, 0]) > 0.05) | (co[:, 1] > -Q['yneck'])))   # below the jaw line only the chin bottom (front part), not the neck
    return ok, ok & (g < 0)
def zone(m, tau, primary=False, box=True):
    '''faces with >= 3 band vertices, or >= 2 contour-edge vertices (both sides of a crease get cut)'''
    ok, core = band(m, tau, primary, box); f1, _ = poly_flags(m, ok, 3); f2, _ = poly_flags(m, core, 2); return f1 | f2
def subdivide(sel_p, cuts=1):
    '''linear subdivision of the polygons flagged in sel_p; returns number of faces subdivided'''
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    es = {e for f in bm.faces if sel_p[f.index] for e in f.edges}
    if es: bmesh.ops.subdivide_edges(bm, edges=list(es), cuts=cuts, use_grid_fill=True, smooth=0.0, quad_corner_type='INNER_VERT')
    bm.to_mesh(me); bm.free(); me.update(); return int(sel_p.sum())
# temporary float layers on the OLD vertices: interpolated by bmesh with everything else
P = co0 - ORG; L = {}
for i in range(3): L[f'_jn{i}'] = nc[:, i]; L[f'_ja{i}'] = (P * ng).sum(1) * ng[:, i]
for k, (i, j) in enumerate([(0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2)]): L[f'_jm{k}'] = ng[:, i] * ng[:, j]
L['_je'] = ear_v.astype(np.float64)   # _jz: zone id of the faces that created a vertex is not needed; _je: ear membership (for the ear alpha)
for k, v in L.items(): at = me.attributes.new(k, 'FLOAT', 'POINT'); at.data.foreach_set('value', v.astype(np.float32))
def poly_flags(m, vf, need):
    pl = get(m.polygons, 'loop_total', 1, np.int32); ps = get(m.polygons, 'loop_start', 1, np.int32); lvv = get(m.loops, 'vertex_index', 1, np.int32)
    cnt = np.add.reduceat(vf[lvv].astype(np.int32), ps); return cnt >= np.minimum(need, pl), pl
log = []
# ---- level 1
sel = np.zeros(len(me.polygons), bool)
if Q['jaw']: sel |= zone(me, Q['tau']) & skin_p
if Q['ears']: f, pl = poly_flags(me, ear_v, 3); sel |= f & skin_p & (zone(me, Q['etau'], box=False) if Q['etau'] < 1 else True)   # ear: only its outline band (rim, lobe), not the bowl
zv = np.zeros(n0, bool); zv[lv[np.repeat(sel, get(me.polygons, 'loop_total', 1, np.int32))]] = True   # old vertices of the level-1 zone
log.append(('L1', subdivide(sel)))
# ---- level 2 (faces are now 4x smaller; the band is recomputed on the new mesh; ears by the interpolated membership layer)
sel = np.zeros(len(me.polygons), bool)
if Q['jaw'] and Q['tau2'] > 0:
    sel |= zone(me, Q['tau2'], True)
if Q['ears'] >= 2:
    f, pl = poly_flags(me, get(me.attributes['_je'].data, 'value', 1, np.float32) > 0.99, 4); sel |= f
if sel.any():
    # only faces made by level 1 (all their vertices lie in the level-1 zone: at least one new vertex), never bag faces
    pl = get(me.polygons, 'loop_total', 1, np.int32); ps = get(me.polygons, 'loop_start', 1, np.int32); lvv = get(me.loops, 'vertex_index', 1, np.int32)
    hasnew = np.add.reduceat((lvv >= n0).astype(np.int32), ps) > 0; sel &= hasnew
    log.append(('L2', subdivide(sel)))
# ---- curved placement of the new vertices + shape keys
n1 = len(me.vertices); A = {k: get(me.attributes[k].data, 'value', 1, np.float32).astype(np.float64) for k in L}
co1 = get(me.vertices, 'co', 3); assert np.abs(co1[:n0] - co0).max() < 1e-7, 'old vertex order / positions changed'
p = co1 - ORG; Av = np.stack([A['_ja0'], A['_ja1'], A['_ja2']], 1); m = [A[f'_jm{k}'] for k in range(6)]
Mp = np.stack([m[0] * p[:, 0] + m[3] * p[:, 1] + m[4] * p[:, 2], m[3] * p[:, 0] + m[1] * p[:, 1] + m[5] * p[:, 2], m[4] * p[:, 0] + m[5] * p[:, 1] + m[2] * p[:, 2]], 1)
alpha = Q['alpha'] + (Q['earalpha'] - Q['alpha']) * np.clip(A['_je'], 0, 1)
d = (Av - Mp) * alpha[:, None]; d[:n0] = 0
# ---- fairing of the zone (old AND new vertices): the old outline is itself a polygon with real corners (flat chin bottom, straight jaw runs), an interpolating
# curve keeps them. Taubin low-pass (no shrink), displacement along the vertex normal only (texture does not slide), zone border fixed, capped at fmax.
fd = np.zeros((n1, 3)); zone_v = np.concatenate([zv, np.ones(n1 - n0, bool)]); zone_v &= ~(np.concatenate([ear_v, A['_je'][n0:] > 0.01]) if not Q['earfair'] else np.zeros(n1, bool))
if Q['fair'] > 0 and zone_v.any():
    e2 = get(me.edges, 'vertices', 2, np.int32); deg = np.zeros(n1); np.add.at(deg, e2.reshape(-1), 1)
    out_nb = np.zeros(n1, bool); out_nb[e2[~zone_v[e2[:, 1]], 0]] = True; out_nb[e2[~zone_v[e2[:, 0]], 1]] = True
    w = zone_v & ~out_nb; w1 = np.zeros(n1, bool); w1[e2[~w[e2[:, 1]], 0]] = True; w1[e2[~w[e2[:, 0]], 1]] = True; wt = w * np.where(w1, 0.5, 1.0)
    X0 = co1 + d; X = X0.copy(); nf = get(me.vertex_normals, 'vector', 3)   # normals of the linear mesh (old vertices: the true geometric normal)
    def lap(Y):
        acc = np.zeros_like(Y); np.add.at(acc, e2[:, 0], Y[e2[:, 1]]); np.add.at(acc, e2[:, 1], Y[e2[:, 0]]); return acc / np.maximum(deg, 1)[:, None] - Y
    for _ in range(4):   # smooth the projection normals themselves
        nf = nf + 0.5 * lap(nf); nf /= np.maximum(np.linalg.norm(nf, axis=1, keepdims=True), 1e-9)
    for it in range(int(Q['fair'])):
        for f_ in (Q['flam'], Q['fmu']):
            st = lap(X) * f_; st = (st * nf).sum(1, keepdims=True) * nf; X = X + st * wt[:, None]
    fd = X - X0; fl = np.linalg.norm(fd, axis=1, keepdims=True); fmx = Q['fmax'] + (Q['efmax'] - Q['fmax']) * np.clip(A['_je'], 0, 1)[:, None]; fd *= np.minimum(1.0, fmx / np.maximum(fl, 1e-12))
    fm = np.linalg.norm(fd[wt > 0], axis=1) * 1000; log.append(('fair verts', int((wt > 0).sum()), 'mm p50 %.2f p95 %.2f max %.2f' % (np.median(fm), np.percentile(fm, 95), fm.max()), 'mean signed along normal %.3f' % ((fd * nf).sum(1)[wt > 0].mean() * 1000)))
d = d + fd
# ---- outline-neutral: the curved placement only ever bulges outwards (through the old vertices, outside the old chords), which grows the silhouette by the
# mean sagitta (IoU of the 3/4 views fell .001). Take the local mean of the signed normal offset (diffused over the zone) off every zone vertex, old ones
# included: the smooth surface then lies ON the old polygon surface on average (old vertices sink by that mean, ~0.1-0.3 mm).
if Q['neutral'] > 0 and Q['fair'] > 0 and zone_v.any():
    sgn = (d * nf).sum(1) * (wt > 0); mfld = sgn.copy()
    for _ in range(int(Q['nit'])): mfld = (mfld + (lap(mfld[:, None])[:, 0] * 0.5)) * (wt > 0)
    d = d - Q['neutral'] * (mfld * wt * (1 - np.clip(A['_je'], 0, 1) * (1 - Q['eneutral'])))[:, None] * nf; log.append(('neutral: mean normal offset mm before %.3f after %.3f, max shift %.2f' % (sgn[wt > 0].mean() * 1000, (d * nf).sum(1)[wt > 0].mean() * 1000, np.abs(mfld).max() * 1000),))
# ---- ears (earfair=1): thin rim, so fairing pulls the rim vertices inwards and the ear shrinks (front IoU -.002). Anchor on the OLD vertices instead: the
# local mean offset of the old ear vertices (normalised diffusion) is taken off all ear vertices, so the faired curve passes through the old outline
# vertices on average and the new vertices sit outside the old chords.
if (Q['earfair'] > 0 or Q['aall'] > 0) and Q['fair'] > 0 and Q['eanchor'] > 0 and zone_v.any():
    je = (np.ones(n1) if Q['aall'] else np.clip(A['_je'], 0, 1)) * (wt > 0); mo = je * (np.arange(n1) < n0); sgn = (d * nf).sum(1); num = sgn * mo; den = mo.copy()
    for _ in range(int(Q['enit'])): num = num + 0.5 * lap(num[:, None])[:, 0]; den = den + 0.5 * lap(den[:, None])[:, 0]
    mfe = num / np.maximum(den, 1e-6) * (den > 1e-4); d = d - Q['eanchor'] * (mfe * je * wt)[:, None] * nf
    log.append(('ear anchor: old ear verts mean normal offset mm before %.3f after %.3f' % (sgn[mo > 0.5].mean() * 1000, (d * nf).sum(1)[mo > 0.5].mean() * 1000),))
kbs = me.shape_keys.key_blocks; assert len(kbs) == len(keys0); kmax = 0.0
for kb, k0 in zip(kbs, keys0):
    c = get(kb.data, 'co', 3); kmax = max(kmax, float(np.abs(c[:n0] - k0).max())); c[:n0] = k0; c += d; kb.data.foreach_set('co', c.reshape(-1))
me.vertices.foreach_set('co', (co1 + d).reshape(-1)); me.update()
# ---- custom normals: old = stored, new = interpolated stored normals
nn = np.stack([A['_jn0'], A['_jn1'], A['_jn2']], 1); nn[:n0] = nc; bad = np.linalg.norm(nn, axis=1) < 0.3; nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
if bad.any():
    vn = get(me.vertex_normals, 'vector', 3); nn[bad] = vn[bad]
for k in L: me.attributes.remove(me.attributes[k])
for p_ in me.polygons: p_.use_smooth = True
me.normals_split_custom_set_from_vertices([Vector(x) for x in nn]); me.update()
# ---- checks
me.calc_loop_triangles(); tris1 = len(me.loop_triangles); oe1 = open_edges(me)
wsum = np.zeros(n1); nb_ = np.zeros(n1, np.int32)
bones = {b.name for b in bpy.data.objects['Armature'].data.bones}; gi = {g.index for g in body.vertex_groups if g.name in bones}
for v in me.vertices:
    for ge in v.groups:
        if ge.group in gi: wsum[v.index] += ge.weight; nb_[v.index] += 1
uv = get(me.uv_layers[0].data, 'uv', 2); dd = np.linalg.norm(d[n0:], axis=1) * 1000 if n1 > n0 else np.zeros(1)
print(f'JAWSUB {TAG} {log} verts {n0} -> {n1} Body tris {tris0} -> {tris1} (+{tris1 - tris0}) | new-vert offset mm p50 {np.median(dd):.2f} p95 {np.percentile(dd, 95):.2f} max {dd.max():.2f}'
      f' | old key drift {kmax:.1e} | open/nonmanifold edges {oe0} -> {oe1} | bone weight sum new verts {wsum[n0:].min():.3f}..{wsum[n0:].max():.3f} (old {wsum[:n0].min():.3f}..{wsum[:n0].max():.3f}) max bones {nb_.max()}'
      f' | keys {len(kbs)} mats {[m_.name for m_ in me.materials]} uv {uv.min():.3f}..{uv.max():.3f}')
me['jawsub'] = 1
if Q['dbg']: np.savez(f'{W}/build/{TAG}_jawsub_dbg.npz', co=co1 + d, n0=n0, d=d, nn=nn)
bpy.ops.wm.save_mainfile()
for o in bpy.data.objects: o.select_set(o.type in ('MESH', 'ARMATURE'))
bpy.ops.export_scene.gltf(filepath=f'{W}/build/{TAG}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_morph=True, export_morph_normal=False, export_skins=True, export_animations=False, export_def_bones=False, export_image_format='AUTO')
print('JAWSUB exported', TAG, 'scene tris', sum(len(o.data.loop_triangles) if o.data.calc_loop_triangles() is None else 0 for o in bpy.data.objects if o.type == 'MESH'))
