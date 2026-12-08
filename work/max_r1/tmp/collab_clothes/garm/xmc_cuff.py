# Clean rolled cuffs (round 3c). xmc_shirtfit folded the sleeve past the cut back over itself; the fold-line vertices are
# shared by outward and re-wound faces (normals average to ~0 -> white flecks), the folded MakeHuman cuff came out ragged,
# and the coarse sleeve (rings ~2.5 cm apart, cut by x only) left a jagged end. Here:
#  1. drop every face touching a folded vertex + stray shirt fragments (< 40 faces);
#  2. snap the sleeve end ring to one plane across the arm (moves along the arm only);
#  3. add a separate roll band: a tube around the sleeve end (ring densified x2), profile = rounded lower lip, flat body,
#     tucked top edge, radius following the sleeve's own cross-section; UVs borrowed per column from the end ring, so the
#     stripes run on along the arm as on a rolled sleeve.
# Runs on the T-space suit npz after xmc_symm. usage: xmc_cuff.py IN.npz OUT.npz [roll_len=0.045 thick=0.006]
import sys, json, collections, numpy as np
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix
IN, OUT = sys.argv[1], sys.argv[2]; KW = dict(a.split('=', 1) for a in sys.argv[3:])
RL, TH = float(KW.get('roll_len', 0.045)), float(KW.get('thick', 0.006))
S = dict(np.load(IN, allow_pickle=True)); X = S['X'].copy(); lab = S['lab'].copy()
SF = [list(map(int, f)) for f in S['SF']]; SUV = [np.array(u, float) for u in S['SUV']]
shirt = int(np.argmax([X[lab == c, 2].mean() for c in range(lab.max() + 1)]))
fold = np.zeros(len(X), bool); fold[:len(S['folded'])] = S['folded']
keep = np.array([not fold[f].any() for f in SF])
# stray fragments: face components (shared vertices) of the shirt smaller than 40 faces
nf = len(SF); fv = [(fi, v) for fi, f in enumerate(SF) if keep[fi] for v in f]
A = coo_matrix((np.ones(len(fv)), ([a for a, _ in fv], [b for _, b in fv])), shape=(nf, len(X))).tocsr()
ncc, cl = connected_components(A @ A.T, directed=False)
cnt = np.bincount(cl, minlength=ncc); small = keep & (cnt[cl] < 40)
isbtn = np.array([abs(u[:, 0].mean() - 2040 / 2048) < 1e-4 and abs(u[:, 1].mean() - (1 - 2040 / 2048)) < 1e-4 for u in SUV]); small &= ~isbtn   # xmc88: placket buttons are small on purpose
info = dict(dropped_folded=int((~keep).sum()), dropped_fragments=int(small.sum())); keep &= ~small
newidx = -np.ones(nf, int); ki = np.flatnonzero(keep); newidx[ki] = np.arange(len(ki))
if 'collarF' in S: cf = newidx[S['collarF']]; S['collarF'] = cf[cf >= 0]
SF = [SF[i] for i in ki]; SUV = [SUV[i] for i in ki]
vuv = {}
for f, u in zip(SF, SUV):
    for v, uu in zip(f, u): vuv.setdefault(v, uu)
pv = {k: S[k] for k in ('X0', 'Xfb', 't_an', 'bca', 'sd') if k in S and len(S[k]) == len(X)}
newX, newF, newUV, src = [], [], [], []
for sg, nm in ((1, 'L'), (-1, 'R')):
    sf = [f for f in SF if lab[f[0]] == shirt and np.sign(X[f, 0].mean()) == sg and np.abs(X[f, 0]).mean() > 0.28]
    e = collections.Counter(tuple(sorted(p)) for f in sf for p in zip(f, f[1:] + f[:1]))
    bv = np.unique(np.array([k for k, v in e.items() if v == 1]))
    ax = np.abs(X[:, 0]); bv = bv[ax[bv] > ax[bv].max() - 0.06]                  # the cuff end loop (not the armhole)
    sv = np.unique([v for f in sf for v in f])
    xe = float(np.median(ax[bv]))
    # sleeve axis from 1 cm slices over the last 8 cm (yz centroid, linear in x)
    cen = np.array([[b + 0.005, *X[sv[(ax[sv] >= b) & (ax[sv] < b + 0.01)]][:, [1, 2]].mean(0)] for b in np.arange(xe - 0.08, xe, 0.01)
                    if ((ax[sv] >= b) & (ax[sv] < b + 0.01)).sum() > 3])
    cy = np.polyfit(cen[:, 0], cen[:, 1], 1); cz = np.polyfit(cen[:, 0], cen[:, 2], 1)
    axc = lambda x: np.stack([np.polyval(cy, x), np.polyval(cz, x)], -1)
    # 2. snap: end-ring verts to x = xe; verts just above that would now cross get pushed up the arm
    X[bv, 0] = sg * xe
    near = sv[(ax[sv] > xe - 0.012) & ~np.isin(sv, bv)]; X[near, 0] = sg * np.minimum(ax[near], xe - 0.012)
    # ring order by angle about the axis
    r2 = X[bv][:, [1, 2]] - axc(np.full(len(bv), xe)); th = np.arctan2(r2[:, 1], r2[:, 0]); o = np.argsort(th)
    bv, th, rr = bv[o], th[o], np.linalg.norm(r2[o], axis=1)
    # densify x2 (angles and radii interpolated; UV of the nearer ring vert so no column straddles a seam)
    n = len(bv); TH_ = np.empty(2 * n); R_ = np.empty(2 * n); UVc = []
    for i in range(n):
        j = (i + 1) % n; dt = (th[j] - th[i]) % (2 * np.pi)
        TH_[2 * i], R_[2 * i] = th[i], rr[i]; TH_[2 * i + 1], R_[2 * i + 1] = th[i] + dt / 2, 0.5 * (rr[i] + rr[j])
        ui, uj = vuv[bv[i]], vuv[bv[j]]
        UVc += [ui, 0.5 * (ui + uj) if np.linalg.norm(ui - uj) < 0.03 else ui]
    # sleeve radius growth up the arm (median radius per height vs at the end)
    def rad_at(x):
        m = sv[np.abs(ax[sv] - x) < 0.008]
        if len(m) < 4: return np.median(rr)
        return np.median(np.linalg.norm(X[m][:, [1, 2]] - axc(ax[m]), axis=1))
    g0 = rad_at(xe - 0.004)
    # per column: the widest sleeve point under the roll (any vertex within +-25 deg and the roll height), so no sleeve
    # vertex pokes out above / through the band (the coarse rings zig-zag)
    um = sv[(ax[sv] > xe - RL - 0.012) & (ax[sv] <= xe + 1e-4)]
    ru = X[um][:, [1, 2]] - axc(ax[um]); tu = np.arctan2(ru[:, 1], ru[:, 0]); nu = np.linalg.norm(ru, axis=1)
    dd = np.abs((TH_[:, None] - tu[None, :] + np.pi) % (2 * np.pi) - np.pi)
    Rcol = np.where(dd < np.radians(25), nu[None, :], 0).max(1)
    Rcol = np.maximum(Rcol, 0.5 * (np.roll(Rcol, 1) + np.roll(Rcol, -1)))
    prof = [(-0.003, 0.45), (0.000, 0.85), (0.006, 1.0), (RL - 0.008, 1.0), (RL - 0.002, 0.8), (RL + 0.002, 0.2)]
    base = sum(len(x) for x in newX) + len(X); rows = []
    for s, f in prof:
        x = xe - s; gr = max(rad_at(min(x, xe - 0.004)) / g0, 1.0)
        c = axc(np.array([x]))[0]; R = np.maximum(R_ * gr, Rcol + 0.002) + TH * f
        P = np.zeros((2 * n, 3)); P[:, 0] = sg * x; P[:, 1] = c[0] + R * np.cos(TH_); P[:, 2] = c[1] + R * np.sin(TH_)
        rows.append(P)
    P = np.vstack(rows); newX.append(P)
    m2 = 2 * n
    for k in range(len(prof) - 1):
        for i in range(m2):
            a, b = base + k * m2 + i, base + k * m2 + (i + 1) % m2; c_, d_ = b + m2, a + m2
            f = [a, b, c_, d_] if sg > 0 else [a, d_, c_, b]
            newF.append(f); newUV.append(np.array([UVc[i], UVc[(i + 1) % m2], UVc[(i + 1) % m2], UVc[i]])[[0, 1, 2, 3] if sg > 0 else [0, 3, 2, 1]])
    src += list(np.tile(bv.repeat(2), len(prof)))
    info[nm] = dict(x_end=round(xe, 3), ring=int(n), tube_verts=len(P), radius_mm=round(float(np.median(rr)) * 1000, 1))
NX = np.vstack(newX); src = np.array(src)
S['X'] = np.vstack([X, NX]); S['lab'] = np.r_[lab, np.full(len(NX), shirt)]
for k, v in pv.items(): S[k] = np.concatenate([v, v[src]]) if v.ndim == 1 else np.vstack([v, v[src] if k != 'X0' else NX])
if 'folded' in S: S['folded'] = np.zeros(len(S['X']), bool)
S['SF'] = np.array(SF + newF, dtype=object); S['SUV'] = np.array(SUV + newUV, dtype=object)
S['cuff_params'] = json.dumps(dict(roll_len=RL, thick=TH))
np.savez(OUT, **S); print('CUFF', info)
