"""Fit the decimated Hunyuan hair onto Jade's head (oj_core_j1c Body) and give it strand flow.
1. push-out: every hair vertex closer than CLEAR (2.5 mm) to the head (or inside it) moves out along the head normal; the
   displacement is diffused over the hair mesh so the surface stays smooth.
2. hairline snap: open boundary vertices of the scalp part (near the head) are pulled to 1.5 mm above the skin, with falloff,
   so the hairline sits on the head instead of floating.
3. flow (strand direction, unit, glTF frame): scalp -> toward the bun base; bun -> wound around the bun axis; locks -> down.
Writes out/hair_fit.npz (V, N, UV, F, flow, region) and out/hair_fit_stats.json."""
import sys, os, json, numpy as np, trimesh, scipy.sparse as sp
sys.path.insert(0, '.'); from lib3d import *
src = sys.argv[1] if len(sys.argv) > 1 else 'out/hair_dec.glb'; out = sys.argv[2] if len(sys.argv) > 2 else 'out/hair_fit.npz'
CLEAR = 0.0025
h = GLB(src); m0 = h.J['meshes'][0]['primitives'][0]
V = h.get(m0['attributes']['POSITION']).astype(float); UV = h.get(m0['attributes']['TEXCOORD_0']).astype(float); F = h.get(m0['indices']).reshape(-1, 3)
g = GLB(CORE); BV, BF = load_mesh(g, 'Body'); keep = BV[BF][:, :, 1].min(1) > 1.25; head = trimesh.Trimesh(BV, BF[keep], process=False)
hm = trimesh.Trimesh(V, F, process=False)
# vertex adjacency (UV seams split vertices: weld by position for smoothing, then map back)
key = np.round(V / 1e-6).astype(np.int64); _, wid, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel()
Fw = inv[F]; nW = inv.max() + 1; Vw = V[wid]
e = np.r_[Fw[:, [0, 1]], Fw[:, [1, 2]], Fw[:, [2, 0]]]; A = sp.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (nW, nW)); A = ((A + A.T) > 0).astype(float).tocsr()
deg = np.asarray(A.sum(1)).ravel(); Dinv = sp.diags(1 / np.maximum(deg, 1))
def diffuse(x, fixed, it=60):
    x = x.copy()
    for _ in range(it):
        y = Dinv @ (A @ x); y[fixed] = x[fixed]; x = y
    return x
def sdist(P):
    cp, dist, tri = trimesh.proximity.closest_point(head, P); n = head.face_normals[tri]; s = np.sign(((P - cp) * n).sum(1)); s[s == 0] = 1
    return s * dist, cp, n
sd, cp, n = sdist(Vw)
stats = dict(before_mm=dict(zip(['p1', 'p5', 'p50'], np.percentile(sd * 1000, [1, 5, 50]).round(2).tolist())), inside_before=int((sd < 0).sum()), under_clear_before=int((sd < CLEAR).sum()))
# 0. face clear (Jade's gate: no hair over the eyes, brows, nose, mouth): hair vertices in front of the inner face
#    (|x| < XL, 1.38 < y < 1.535, z > 0.025) move sideways to |x| = XL (6.0 cm face core + 6 mm); diffused, 4 rounds.
XL = 0.066
for rnd in range(4):
    off = (np.abs(Vw[:, 0]) < XL) & (Vw[:, 1] > 1.38) & (Vw[:, 1] < 1.535) & (Vw[:, 2] > 0.025)
    if not off.any(): break
    D = np.zeros_like(Vw); D[off, 0] = (np.sign(Vw[off, 0]) * XL - Vw[off, 0]) * 1.02
    Vw = Vw + diffuse(D, off, it=40)
stats_face = int(off.sum())
sd, cp, n = sdist(Vw)
# 1. push-out: target displacement on offending vertices, diffused (offenders stay fixed at their target)
for rnd in range(3):
    need = np.maximum(CLEAR - sd, 0); D = n * need[:, None]
    bad = need > 0
    Dd = diffuse(D * bad[:, None], bad, it=40)
    Vw = Vw + Dd; sd, cp, n = sdist(Vw)
# 2. hairline snap: boundary vertices within 12 mm of the head -> 1.5 mm above it
bnd = np.unique(trimesh.Trimesh(Vw, Fw, process=False).outline().entities[0].points) if False else None
ed = np.sort(e, 1); u, c = np.unique(ed, axis=0, return_counts=True); bverts = np.unique(u[c == 1])
near = bverts[(sd[bverts] < 0.012) & (Vw[bverts, 1] > 1.42)]
Dt = np.zeros_like(Vw); Dt[near] = n[near] * (0.0015 - sd[near])[:, None]
fixed = np.zeros(nW, bool); fixed[near] = True
Dd = diffuse(Dt, fixed, it=25); Vw = Vw + Dd; sd, cp, n = sdist(Vw)
stats.update(face_clear_last_round=stats_face, after_mm=dict(zip(['p1', 'p5', 'p50'], np.percentile(sd * 1000, [1, 5, 50]).round(2).tolist())), inside_after=int((sd < 0).sum()),
             under_2mm_after=int((sd < 0.002).sum()), hairline_snapped=int(len(near)), verts=int(nW), faces=int(len(F)))
# 2b. canonical forehead hairline (Jade's approved high centre-parted hairline, out/hairline_front.json from the hair-down build):
#     forehead boundary vertices move along the camera-up axis of the front view onto that line (both ways: fills notches and
#     lifts hair that hangs lower), re-seated 1.5 mm above the skin; displacement diffused into the hair.
import os
if os.environ.get('HL2B') and os.path.exists('out/hairline_front.json'):   # off: stretched faces at the notches (renders/c)
    HL = {int(k): v for k, v in json.load(open('out/hairline_front.json')).items()}
    cf = cams.cam('head_front'); kf = cf.res / cf.S * cf.s
    bset = np.zeros(nW, bool); bset[bverts] = True
    fb = np.nonzero(bset & (Vw[:, 2] > 0.0) & (Vw[:, 1] > 1.48) & (np.abs(Vw[:, 0]) < 0.075) & (sd < 0.015))[0]
    uv, _ = cf.project(Vw[fb]); D = np.zeros_like(Vw); moved = 0
    for i, (u, v) in zip(fb, uv):
        t = HL.get(int(round(u)))
        if t is None: continue
        dv = v - t
        if abs(dv) > 1.5: D[i] = cf.y * dv / kf; moved += 1
    fixed = np.zeros(nW, bool); fixed[fb] = True
    Vw = Vw + diffuse(D, fixed, it=30); sd, cp, n = sdist(Vw)
    Vw[fb] = cp[fb] + n[fb] * 0.0015; sd, cp, n = sdist(Vw)
    stats['hairline_moved'] = int(moved)
# 2c. trim to the canonical forehead hairline: drop hair faces lying on the forehead (all 3 verts within 15 mm of the skin, y > 1.47)
#     whose front-view projection is below the approved hairline (out/hairline_front.json, + 3 px) and above the brows.
#     Then the new boundary is smoothed along itself (tangential, 6 passes) and re-seated 1.5 mm above the skin.
TRIM = 0
if os.environ.get('TRIM', '1') == '1' and os.path.exists('out/hairline_front.json'):
    HL = {int(k): v for k, v in json.load(open('out/hairline_front.json')).items()}
    cf = cams.cam('head_front'); uvw, _ = cf.project(Vw); brow = cf.project(np.array([0, 1.515, 0.08]))[0][0][1]
    below = np.array([(HL.get(int(round(u)), 1e9) + 3 < v < brow) for u, v in uvw])
    onskin = (sd < 0.015) & (Vw[:, 1] > 1.47) & (Vw[:, 2] > 0.0)
    dropf = (below & onskin)[Fw].all(1)
    TRIM = int(dropf.sum()); keepf = ~dropf; F = F[keepf]; Fw = Fw[keepf]
    e = np.r_[Fw[:, [0, 1]], Fw[:, [1, 2]], Fw[:, [2, 0]]]
    ed = np.sort(e, 1); u_, c_ = np.unique(ed, axis=0, return_counts=True); bE = u_[c_ == 1]
    for _ in range(6):
        acc = np.zeros_like(Vw); cnt = np.zeros(nW); np.add.at(acc, bE[:, 0], Vw[bE[:, 1]]); np.add.at(acc, bE[:, 1], Vw[bE[:, 0]]); np.add.at(cnt, bE[:, 0], 1); np.add.at(cnt, bE[:, 1], 1)
        bv = (cnt == 2) & onskin
        Vw[bv] = 0.5 * Vw[bv] + 0.5 * acc[bv] / 2
    sd, cp, n = sdist(Vw); bv = np.unique(bE); bv = bv[onskin[bv]]; Vw[bv] = cp[bv] + n[bv] * 0.0015; sd, cp, n = sdist(Vw)
stats['trimmed_forehead_faces'] = TRIM
# 3. regions + flow
hc = np.array([0.0, 1.50, -0.005])                       # head centre (between the ears)
far = sd > 0.025
cand = far & (Vw[:, 2] < -0.085) & (Vw[:, 1] > 1.47)
Cb = Vw[cand].mean(0); ax = (Cb - hc) / np.linalg.norm(Cb - hc)
rb = np.linalg.norm(Vw - Cb, axis=1); bun_w = np.clip((0.075 - rb) / 0.02, 0, 1)
lock_w = np.clip((1.46 - Vw[:, 1]) / 0.03, 0, 1) * (1 - bun_w)
VN = trimesh.Trimesh(Vw, Fw, process=False).vertex_normals
def tang(f): f = f - VN * (f * VN).sum(1, keepdims=True); return f / (np.linalg.norm(f, axis=1, keepdims=True) + 1e-9)
f_scalp = tang(np.broadcast_to(Cb, Vw.shape) - Vw)
f_bun = tang(np.cross(ax, Vw - Cb))
f_lock = tang(np.broadcast_to([0, -1.0, 0], Vw.shape))
w_s = (1 - bun_w) * (1 - lock_w)
flow = tang(f_scalp * w_s[:, None] + f_bun * bun_w[:, None] + f_lock * lock_w[:, None])
for _ in range(10): flow = tang(Dinv @ (A @ flow) + 0.5 * flow)
region = np.where(bun_w > 0.5, 2, np.where(lock_w > 0.5, 3, 1))
stats.update(bun_centre=Cb.round(4).tolist(), bun_axis=ax.round(3).tolist(), region_counts={k: int((region == i).sum()) for k, i in (('scalp', 1), ('bun', 2), ('locks', 3))})
# back to split (seam) vertices
Vs = Vw[inv]; Ns = trimesh.Trimesh(Vw, Fw, process=False).vertex_normals[inv]
np.savez(out, V=Vs, N=Ns, UV=UV, F=F, flow=flow[inv], region=region[inv], sd=sd[inv])
json.dump(stats, open(out.replace('.npz', '_stats.json'), 'w'), indent=1); print(json.dumps(stats))
