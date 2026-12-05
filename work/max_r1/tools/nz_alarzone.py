# nz_alarzone.py TAG [x0= x1= y0= y1= z0= u0= v0= size= out=] : Max r5 nz (port of Jade r22 tools/alarzone23.py; Max literals: nose 4 mm higher, MH_Face only, jaw island excluded,
# islands at u .19-.30 v .095-.15 of the 4096 atlas (free strip between the swatches and the ear islands)). Original header:
# alarzone23.py TAG [x0= x1= y0= y1= z0=] : r22 nose. Triangle set for the ALAR-CREASE uv islands (fitlib.new_uvs, env N23_ALARUV=build/alar23_zone.npz): skin triangles
# beside each nostril wing that are NOT in the muzzle island / lip rim / mouth zones and stand steep to the uv sphere (sliver uvs = crack + ticks beside the wing).
# One edge-connected patch per side (largest component in the box), whole quads, pinholes filled. Base topology (15772 tris). Writes build/alar23_zone.npz (FREEZE it).
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
os.environ.pop('NOSE5UV', None)
from fitlib import *
import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components
TAG = sys.argv[1]; Aa = dict(a.split('=') for a in sys.argv[2:] if '=' in a); fa = lambda k, d: float(Aa.get(k, d))
st = np.load(f'{W15}/build/{TAG}_fit.npz'); D = load(f'{W15}/build/r13d_base.npz'); b = D['Body']; tri = b['tri']; mats = list(b['mats']); mat = b['tri_mat']; V = st['Vb']; nT = len(tri)
uv = new_uvs(D)[0].reshape(nT, 3, 2)
skin = mat == mats.index('MH_Face'); ear = (b['w_ears'][tri] > 0.5).all(1)
uc = uv.mean(1); strip = uc[:, 1] < 0.16   # anything already on an island / swatch in the bottom strip (jaw island, ear islands, swatches)
jz = jaw_zone_tris(b) if os.environ.get('JAWUV') else np.zeros(nT, bool)
free = skin & ~ear & ~strip & ~jz
P = V[tri]; ax = np.abs(P[..., 0]); box = (ax.min(1) > fa('x0', 0.006)) & (ax.max(1) < fa('x1', 0.040)) & (P[..., 1].min(1) > fa('y0', 1.420)) & (P[..., 1].max(1) < fa('y1', 1.464)) & (P[..., 2].min(1) > fa('z0', 0.078))
# sliver measure: texel area per mm2 relative to the face median
e1 = uv[:, 1] - uv[:, 0]; e2 = uv[:, 2] - uv[:, 0]; au = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]); a3 = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) + 1e-12
dens = au / a3; med = np.median(dens[free & (np.abs(P[..., 0]).max(1) < 0.05) & (P[..., 2].min(1) > 0.07) & (au > 0)]); rel = dens / med
l1 = np.linalg.norm(uv - np.roll(uv, 1, 1), axis=-1); l3 = np.linalg.norm(P - np.roll(P, 1, 1), axis=-1) + 1e-9; an = (l1 / l3); aniso = an.max(1) / np.maximum(an.min(1), 1e-9)
cand = free & box
def comps(m):
    idx = np.nonzero(m)[0]; em = {}
    for k, t3 in zip(idx, tri[idx]):
        for a_, b_ in ((t3[0], t3[1]), (t3[1], t3[2]), (t3[2], t3[0])): em.setdefault((min(a_, b_), max(a_, b_)), []).append(k)
    pr = np.array([(v[0], v[1]) for v in em.values() if len(v) == 2]).reshape(-1, 2); G = sp.coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), shape=(nT, nT)); return connected_components(G, directed=False)[1]
if fa('ring', 1) >= 0:   # default: the sliver triangles + 'ring' rings of vertex neighbours (inside the box), not the whole box (keeps the fitted cheek texels)
    g = cand & ((rel < fa('relmax', 0.5)) | (aniso > fa('anmax', 3.0)))
    for _ in range(int(fa('ring', 1))): zv_ = np.zeros(len(V), bool); zv_[tri[g]] = True; g = cand & zv_[tri].any(1)
    zv_ = np.zeros(len(V), bool); zv_[tri[g]] = True; cand = cand & (g | zv_[tri].all(1))
sel = np.zeros(nT, bool)
for s in (1, -1):
    m = cand & ((P[..., 0].mean(1) * s) > 0); l = comps(m); cnt = np.bincount(l[m]); big = cnt.argmax(); sel |= m & (l == big)
    print('NZALAR side', s, 'box tris', int(m.sum()), 'largest comp', int(cnt.max()), flush=True)
sel = quad_expand(b, sel) & free
# fill: free triangles whose 3 vertices are all zone vertices
zv = np.zeros(len(V), bool); zv[tri[sel]] = True; sel |= free & zv[tri].all(1) & box
sel = quad_expand(b, sel) & free
bad = sel & ((rel < 0.35) | (aniso > 4)); allbad = cand & ((rel < 0.35) | (aniso > 4))
print('NZALAR', TAG, 'tris', int(sel.sum()), 'per side', int((sel & (P[..., 0].mean(1) > 0)).sum()), int((sel & (P[..., 0].mean(1) < 0)).sum()), 'sliver tris in zone', int(bad.sum()), 'in box', int(allbad.sum()), 'rel density p5/p50', np.percentile(rel[sel], [5, 50]).round(2))
def mvc_uv(V, t, org, size):
    """like fitlib.tutte_uv (boundary on a circle by arc length) but with MEAN-VALUE weights on the fitted shape: far less texel crowding than uniform weights. Disc patches only."""
    import scipy.sparse.linalg as spl
    vid, inv = np.unique(t, return_inverse=True); tt = inv.reshape(-1, 3); n = len(vid); Pq = V[vid].astype(np.float64); cnt = {}
    for a_, b_ in np.concatenate([tt[:, [0, 1]], tt[:, [1, 2]], tt[:, [2, 0]]]): cnt[(min(a_, b_), max(a_, b_))] = cnt.get((min(a_, b_), max(a_, b_)), 0) + 1
    be = [e for e, k in cnt.items() if k == 1]; nb = {}
    for a_, b_ in be: nb.setdefault(a_, []).append(b_); nb.setdefault(b_, []).append(a_)
    if any(len(x) != 2 for x in nb.values()): return None
    s0 = be[0][0]; lp = [s0]; prev = None; cur = s0
    while True:
        nx = [x for x in nb[cur] if x != prev]; prev, cur = cur, nx[0]
        if cur == s0: break
        lp.append(cur)
    if len(lp) != len(nb): return None
    rows = []; cols = []; vals = []
    for tr in tt:
        for k in range(3):
            i, j, l = tr[k], tr[(k + 1) % 3], tr[(k + 2) % 3]; a = Pq[j] - Pq[i]; c = Pq[l] - Pq[i]; la = np.linalg.norm(a) + 1e-12; lc = np.linalg.norm(c) + 1e-12
            th = np.arccos(np.clip(a @ c / (la * lc), -1, 1)); tn = np.tan(th / 2); rows += [i, i]; cols += [j, l]; vals += [tn / la, tn / lc]
    Wm = sp.coo_matrix((vals, (rows, cols)), shape=(n, n)).tocsr(); L = sp.diags(np.asarray(Wm.sum(1)).ravel()) - Wm
    seg = np.linalg.norm(np.diff(Pq[lp + lp[:1]], axis=0), axis=1); th = 2 * np.pi * np.r_[0, np.cumsum(seg)[:-1]] / seg.sum(); X = np.zeros((n, 2)); bi = np.array(lp); X[bi] = np.stack([np.cos(th), np.sin(th)], 1)
    fr = np.setdiff1d(np.arange(n), bi)
    if len(fr): X[fr] = np.stack([spl.spsolve(L[fr][:, fr].tocsc(), -(L[fr][:, bi] @ X[bi, k])) for k in range(2)], 1)
    return ((X * 0.5 + 0.5) * size + np.array(org))[tt]
auv = np.zeros((int(sel.sum()), 3, 2)); sidx = np.nonzero(sel)[0]; lc_ = comps(sel)[sidx]; cl_ = sorted(np.unique(lc_), key=lambda c: P[sidx[lc_ == c]][..., 0].mean())
assert len(cl_) <= 2, ('components', len(cl_))
for slot, c in enumerate(cl_):
    k = lc_ == c; o = (fa('u0', 0.19) + slot * fa('size', 0.05) * 1.15, fa('v0', 0.097)); q = mvc_uv(V, tri[sidx[k]], o, fa('size', 0.05))
    if q is None: print('NZALAR comp', slot, 'not a disc: uniform Tutte'); q = tutte_uv(V, tri[sidx[k]], o, fa('size', 0.05))
    e1q = q[:, 1] - q[:, 0]; e2q = q[:, 2] - q[:, 0]; sq = e1q[:, 0] * e2q[:, 1] - e1q[:, 1] * e2q[:, 0]
    if (sq < 0).sum() > (sq > 0).sum(): q = q.copy(); q[..., 0] = 2 * (o[0] + fa('size', 0.05) / 2) - q[..., 0]   # Max: keep every island front-facing in uv (mirror u about the island centre)
    auv[k] = q
auv = auv.astype(np.float32)
e1 = auv[:, 1] - auv[:, 0]; e2 = auv[:, 2] - auv[:, 0]; sg = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]; a3s = a3[sel]; d2 = np.abs(sg) / a3s
print('NZALAR island uv: flipped', int(min((sg > 0).sum(), (sg < 0).sum())), 'degenerate', int((np.abs(sg) < 1e-9).sum()), 'density min/p5/p50 rel', (np.percentile(d2, [0, 5, 50]) / np.median(d2)).round(2), 'texels per mm p50', round(float(np.sqrt(np.median(d2)) * 4096 / 1000), 2), 'u', auv[..., 0].min().round(3), auv[..., 0].max().round(3), 'v', auv[..., 1].min().round(3), auv[..., 1].max().round(3))
np.savez(Aa.get('out', f'{W15}/build/nz_alar.npz'), alar=sel, uv=auv, rel=rel.astype(np.float32), aniso=aniso.astype(np.float32))
