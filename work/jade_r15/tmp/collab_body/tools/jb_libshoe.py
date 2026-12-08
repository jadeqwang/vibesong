# copied from Max work/max_r1/tmp/collab_clothes/garm/xmc_libshoe.py (read-only original); BODY may be a Jade body npz.
# Library sneaker -> Max's feet (round 3c): "Shoes" by Poly by Google, CC-BY 3.0, https://poly.pizza/m/0ASn5OTnrkz
# (shoe_lib/pp_shoes, credit required). Low-top laced cupsole pair; its 256 px palette texture has no logos/prints.
# Per foot: one shoe of the pair (chosen by fit, either native or x-mirrored), rigid similarity onto the T-proxy foot
# (heel->toe axis in the ground plane, heel at the foot's heel minus a back wall, centred on the foot line, sole under
# the foot), uniform scale to the shoe length, optional sole thickening; then the body is cleared with a smooth local push.
# Output npz in the xmc_shoes.py format (X, lab, SF, SUV, keep) + painted palette texture (cream, drawing-sampled).
# usage: xmc_libshoe.py BODY_T.glb OUT.npz OUT_TEX.png [len=0.27 wid_s=1.0 sole_add=0.010 drop=0.040 back=0.012]
import sys, numpy as np, trimesh, cv2
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/torso/tools'); from xmc_glb import GLB
D = '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes'
BODY, OUT, OTEX = sys.argv[1:4]; KW = dict(a.split('=', 1) for a in sys.argv[4:])
LEN = float(KW.get('len', 0.27)); WS = float(KW.get('wid_s', 1.0)); SOLE_ADD = float(KW.get('sole_add', 0.010))
DROP = float(KW.get("drop", 0.040)); BACK = float(KW.get("back", 0.012)); CLEAR = float(KW.get("clear", 0.004))
SRC = KW.get('src', f'{D}/shoe_lib/pp_shoes/model.glb'); SINGLE = int(KW.get('single', 0)); TEXIN = KW.get('tex', '')
s = trimesh.load(SRC).to_geometry()
if s.visual is None or getattr(s.visual, 'uv', None) is None:      # untextured glb (decimated sneaker): read TEXCOORD_0 directly
    sys.path.insert(0, f'{D}/torso/tools'); from xmc_glb import GLB as _G
    _g = _G(SRC); _pr = _g.J['meshes'][0]['primitives'][0]
    s = trimesh.Trimesh(s.vertices, _g.get(_pr['indices']).reshape(-1, 3), process=False)   # node transforms applied by trimesh, same vertex order
    _uv = _g.get(_pr['attributes']['TEXCOORD_0']).astype(float); _uv[:, 1] = 1 - _uv[:, 1]   # glTF v-down -> trimesh v-up
    s.visual = trimesh.visual.TextureVisuals(uv=_uv)
V0 = np.stack([s.vertices[:, 0], -s.vertices[:, 2], s.vertices[:, 1]], 1)          # glTF -> Blender frame (z up)
F0 = s.faces; UV0 = s.visual.uv
# split the pair: faces grouped by connected components, components clustered by their centroid along the pair axis
cc = trimesh.graph.connected_components(s.face_adjacency, nodes=np.arange(len(F0)), min_len=1)
fc = V0[F0].mean(1); pa = int(np.argmax(np.ptp(fc[:, :2], 0) * [1, 1]))
cen = np.array([fc[c].mean(0) for c in cc]); size = np.array([len(c) for c in cc])
pa = 1 if np.ptp(cen[:, 0]) < np.ptp(cen[:, 1]) else 0                               # pair separated across the length axis
if SINGLE: pa = 1 if np.ptp(V0[:, 0]) > np.ptp(V0[:, 1]) else 0                     # one shoe: lateral = the shorter ground axis
la = 1 - pa                                                                          # length axis
mid = np.median(cen[:, pa]); side = np.zeros(len(F0), int)
for c, ce in zip(cc, cen): side[c] = int(ce[pa] > mid)
fshoe = np.arange(len(F0)) if SINGLE else np.flatnonzero(side == 0)
if SINGLE and int(KW.get('min_cc', 0)):   # drop floating scan crumbs (decimated sneaker: ~1.2k tiny components)
    _mm = trimesh.Trimesh(V0.copy(), F0.copy(), process=False); _mm.merge_vertices(digits_vertex=5)   # connectivity by position (UV seams split verts)
    _cc = trimesh.graph.connected_components(_mm.face_adjacency, nodes=np.arange(len(F0)), min_len=1)
    big = np.concatenate([c for c in _cc if len(c) >= int(KW['min_cc'])]); fshoe = np.sort(big); print('MIN_CC kept faces', len(fshoe), 'of', len(F0))                                                    # one shoe; the other foot gets its mirror
vs = np.unique(F0[fshoe]); remap = -np.ones(len(V0), int); remap[vs] = np.arange(len(vs))
SV = V0[vs]; SFc = remap[F0[fshoe]]; SUVc = UV0[F0[fshoe]]
if int(KW.get('smooth', 0)):   # xmc85: Taubin-smooth the decimated scan (crumpled side panels), welded by position so UV seams move together
    from scipy.sparse import csr_matrix
    key = np.round(SV / (np.ptp(SV, 0).max() * 1e-5)).astype(np.int64); _, wid = np.unique(key, axis=0, return_inverse=True); wid = wid.ravel()
    Fw = wid[SFc]; nw = wid.max() + 1; e = np.concatenate([Fw[:, [0, 1]], Fw[:, [1, 2]], Fw[:, [2, 0]]])
    A = csr_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(nw, nw)); A = ((A + A.T) > 0).astype(float); deg = np.maximum(A.sum(1).A1, 1)[:, None]
    es = np.sort(e, 1); u_, c_ = np.unique(es, axis=0, return_counts=True); bnd = np.zeros(nw, bool); bnd[u_[c_ == 1].ravel()] = True
    Pw = np.zeros((nw, 3)); Pw[wid] = SV
    zf = (Pw[:, 2] - Pw[:, 2].min()) / np.ptp(Pw[:, 2]); bnd |= zf < float(KW.get('smooth_zmin', 0.0))   # keep the sole (ribs, edge line) crisp
    for it in range(int(KW['smooth'])):
        for lam in (0.5, -0.53):
            Pw = np.where(bnd[:, None], Pw, Pw + lam * ((A @ Pw) / deg - Pw))
    SV = Pw[wid]
# shoe frame: length axis la; toe = the lower end (collar/heel end is taller)
L0 = SV[:, la]; lo, hi = L0.min(), L0.max(); top_lo = SV[L0 < lo + 0.25 * (hi - lo), 2].max(); top_hi = SV[L0 > hi - 0.25 * (hi - lo), 2].max()
toe_sign = 1 if top_hi < top_lo else -1
def shoe_local(P):   # -> (u along heel->toe, v lateral, w up), origin at heel bottom centre
    u = (P[:, la] - (lo if toe_sign > 0 else hi)) * toe_sign
    v = P[:, pa] - SV[:, pa].mean(); w = P[:, 2] - SV[:, 2].min(); return np.stack([u, v, w], 1)
Q = shoe_local(SV); Ls = Q[:, 0].max(); k0 = LEN / Ls
# sole: the palette cell (u>.5, v>.5) is the sole (dark navy in the source); thicken it downward
fu = SUVc.mean(1); fcell = (fu[:, 0] > 0.5).astype(int) + 2 * (fu[:, 1] > 0.5).astype(int)
if BODY.endswith('.npz'):                                   # Jade (jb_rigbody OUT_body.npz, Blender frame)
    _B = np.load(BODY); G = _B['V']; GF = _B['F']
else:
    g = GLB(BODY); pr = g.J['meshes'][0]['primitives'][0]
    Pg = g.get(pr['attributes']['POSITION']).astype(float); G = np.stack([Pg[:, 0], -Pg[:, 2], Pg[:, 1]], 1); GF = g.get(pr['indices']).reshape(-1, 3)
gb = trimesh.Trimesh(G, GF, process=False)
out_X, out_F, out_UV, info = [], [], [], dict(source=KW.get('credit', 'Shoes by Poly by Google, CC-BY 3.0, poly.pizza/m/0ASn5OTnrkz'), len=LEN, scale=round(k0, 5))
for sg, nm in ((1, 'L'), (-1, 'R')):
    fm = (G[:, 2] < 0.10) & (np.sign(G[:, 0]) == sg) & (np.abs(G[:, 0]) > 0.02)
    P = G[fm]; c2 = P[:, :2].mean(0); U_, S_, Vt = np.linalg.svd(P[:, :2] - c2, full_matrices=False); d = Vt[0]
    if d[1] > 0: d = -d                                                              # toe is -y (forward)
    lat = np.array([-d[1], d[0]]); t = (P[:, :2] - c2) @ d; heel = c2 + d * t.min(); flen = np.ptp(t)
    fl = (P[:, :2] - c2) @ lat; fw = np.ptp(fl); floor = P[:, 2].min()
    best = None
    for mir in (1, -1):
        q = Q.copy(); q[:, 1] *= mir
        q = q * k0; q[:, 1] *= WS; q[:, 2] *= float(KW.get('ht_s', 1.0))
        q[:, 2] *= 1 - (1 - float(KW.get('ht_heel', 1.0))) * np.clip(1 - q[:, 0] / (0.3 * LEN), 0, 1)   # xmc85: lower heel counter/tab (poked through the back hem)
        X = np.zeros_like(q)
        base = heel - d * BACK
        X[:, :2] = base[None] + q[:, :1] * d[None] + q[:, 1:2] * lat[None] + (fl.min() + fl.max()) / 2 * lat[None] * 0
        X[:, :2] += lat[None] * ((P[:, :2] - heel) @ lat).mean()
        X[:, 2] = floor - DROP + q[:, 2]
        cp, dist, tt = trimesh.proximity.closest_point(gb, X); sd = np.sign(((X - cp) * gb.face_normals[tt]).sum(1)) * dist
        # foot inside the shoe: body foot verts must be inside the shoe hull -> count foot verts outside the shoe mesh
        sm = trimesh.Trimesh(X, SFc[:, ::mir] if mir < 0 else SFc, process=False)
        outside = int((~sm.contains(P[::4])).sum()) if sm.is_watertight else int((sd < 0).sum())
        score = outside + int((sd < 0).sum())
        if best is None or score < best[0]: best = (score, mir, X, sd)
    score, mir, X, sd = best
    Fm = SFc[:, ::-1] if mir < 0 else SFc; UVm = SUVc[:, ::-1] if mir < 0 else SUVc
    # sole thickening: verts of sole faces below 60 % of the sole height move down by SOLE_ADD (top of the sole stays)
    solev = np.unique(Fm[fcell == 3]); hs = X[solev, 2].max() - X[solev, 2].min(); zb = X[:, 2].min()
    wgt = np.zeros(len(X)); wgt[solev] = np.clip(1 - (X[solev, 2] - zb) / max(hs, 1e-6), 0, 1)
    X[:, 2] -= SOLE_ADD * wgt
    # clearance push (smooth, local)
    e = np.array([(a, b) for f in Fm for a, b in zip(f, np.roll(f, -1))]); n = len(X)
    from scipy.sparse import csr_matrix
    A = csr_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)); A = ((A + A.T) > 0).astype(float); deg = np.maximum(A.sum(1).A1, 1)[:, None]
    hist = []
    for it in range(int(KW.get("its", 16))):
        cp, dist, tt = trimesh.proximity.closest_point(gb, X); sd = np.sign(((X - cp) * gb.face_normals[tt]).sum(1)) * dist
        need = np.where(sd > -0.03, np.clip(CLEAR - sd, 0, None), 0); hist.append(round(float(need.max() * 1000), 1))
        if need.max() < 2e-4: break
        Dv = need[:, None] * gb.face_normals[tt]
        for k in range(4): Dv = np.where(need[:, None] > 0, Dv, 0.7 * (A @ Dv) / deg)
        X = X + Dv
    info[nm] = dict(mirrored=bool(mir < 0), foot_len_mm=round(flen * 1000), foot_w_mm=round(fw * 1000), shoe_len_mm=round(float(np.ptp((X[:, :2] - heel) @ d)) * 1000),
                    sole_z_min=round(float(X[:, 2].min()), 4), fit_score=int(score), push_mm=hist)
    off = sum(len(x) for x in out_X); out_X.append(X); out_F.append(Fm + off); out_UV.append(UVm)
X = np.vstack(out_X); SF = np.vstack(out_F); SUV = np.vstack(out_UV)
lab = np.zeros(len(X), int)
np.savez(OUT, X=X, lab=lab, SF=np.array([list(f) for f in SF], dtype=object), SUV=np.array([u for u in SUV], dtype=object), keep=np.arange(len(SF)))
# texture: palette cells re-painted cream (drawing shoe ~RGB 213,199,188); sole a lighter cream, laces/white panel lightest
if TEXIN:
    import shutil; shutil.copy(TEXIN, OTEX); print('LIBSHOE', info); sys.exit(0)
tex = np.zeros((256, 256, 3), np.uint8)                       # image rows: top = v 1
C = {0: (222, 210, 199), 1: (211, 197, 186), 2: (209, 196, 185), 3: (228, 219, 208)}   # RGB per cell (u>.5)+2(v>.5)
for c, rgb in C.items():
    u0 = 128 * (c % 2); r0 = 0 if c >= 2 else 128
    tex[r0:r0 + 128, u0:u0 + 128] = rgb[::-1]
cv2.imwrite(OTEX, tex)
print('LIBSHOE', info)
