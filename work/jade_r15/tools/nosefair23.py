# nosefair23.py TAG [ang=45 xmax=0.009 y0=1.4165 y1=1.4305 it=30 lam=0.5 ring=1 cap=0.0015] : r22 nose. The q34 'philtrum seam' is GEOMETRY: a crease (dihedral > 60 deg) running
# down the philtrum column beside the midline (left by the r19 columella / sill sculpt), lit as a hard line in 3/4. Fairs it: vertices on skin edges with a dihedral above
# 'ang' inside the philtrum strip (|x| < xmax, y0 < y < y1; the nostril pits at |x| .012 stay) + 'ring' rings take 'it' steps of umbrella smoothing (rest of the mesh fixed),
# move capped at 'cap' m. Edits Vb in build/TAG_fit.npz (backup TAG_fit_prenosefair23.npz); expression keys are deltas, so they follow. Run as the LAST prep step.
import sys, os, numpy as np
W = '/home/jade/Documents/vibesong/work/jade_r15'; TAG = sys.argv[1]; Aa = dict(a.split('=') for a in sys.argv[2:] if '=' in a); fa = lambda k, d: float(Aa.get(k, d))
pf = f'{W}/build/{TAG}_fit.npz'; bk = pf.replace('.npz', '_prenosefair23.npz')
if not os.path.exists(bk): import shutil; shutil.copy(pf, bk)
st = dict(np.load(bk)); D = np.load(f'{W}/build/r13d_base.npz', allow_pickle=True); tri = D['Body/tri']; mats = list(D['Body/mats']); mat = D['Body/tri_mat']; V = st['Vb'].astype(np.float64).copy(); V0 = V.copy()
skin = np.isin(mat, [mats.index('MH_Skin'), mats.index('MH_Face')])
def creases(V, th):
    P = V[tri]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    box = skin & (np.abs(P[..., 0]).max(1) < fa('xmax', 0.009)) & (P[..., 1].min(1) > fa('y0', 1.4165)) & (P[..., 1].max(1) < fa('y1', 1.4305)) & (P[..., 2].min(1) > 0.085); em = {}
    for k in np.nonzero(box)[0]:
        t = tri[k]
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): em.setdefault((min(a, b), max(a, b)), []).append(k)
    out = [(e, np.degrees(np.arccos(np.clip(n[ks[0]] @ n[ks[1]], -1, 1)))) for e, ks in em.items() if len(ks) == 2]; ang = np.array([a for _, a in out]); ed = np.array([e for e, _ in out]); return ed[ang > th], ang
ce, ang0 = creases(V, fa('ang', 45)); sel = np.zeros(len(V), bool); sel[ce.reshape(-1)] = True
nb = [set() for _ in range(len(V))]
for t in tri[skin]:
    for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): nb[a].add(b); nb[b].add(a)
for _ in range(int(fa('ring', 1))):
    s2 = sel.copy()
    for v in np.nonzero(sel)[0]: s2[list(nb[v])] = True
    sel = s2
sel &= (np.abs(V[:, 0]) < fa('xmax', 0.009) + 0.002) & (V[:, 1] > fa('y0', 1.4165)) & (V[:, 1] < fa('y1', 1.4305) + 0.001)
if fa('pits', 0) > 0:   # the two collapsed nostril-pit fans under the nostrils (dihedral > 90 deg: 'x' specks): skin verts within 'pits' m (xy) of the fan centres
    sv_ = np.zeros(len(V), bool); sv_[tri[skin]] = True; P_ = V[tri]; n_ = np.cross(P_[:, 1] - P_[:, 0], P_[:, 2] - P_[:, 0]); n_ /= np.linalg.norm(n_, axis=1, keepdims=True) + 1e-12
    for sx in (1, -1):
        c0 = np.array([sx * fa('pitx', 0.0118), fa('pity', 1.4285)]); near = sv_ & (np.linalg.norm(V[:, :2] - c0, axis=1) < 0.004) & (V[:, 2] > 0.09); deg = np.array([len(nb[v]) if near[v] else 0 for v in range(len(V))]); hub = int(deg.argmax())   # fan centre = highest valence
        pv = sv_ & (np.linalg.norm(V - V[hub], axis=1) < fa('pits', 0)); sel |= pv; print('NOSEFAIR23 pit', sx, 'hub', hub, V[hub].round(4).tolist(), 'valence', int(deg.max()), 'verts', int(pv.sum()))
idx = np.nonzero(sel)[0]; lam = fa('lam', 0.5); cap = fa('cap', 0.0015)
Pn = V0[tri[skin]]; fn_ = np.cross(Pn[:, 1] - Pn[:, 0], Pn[:, 2] - Pn[:, 0]); vn = np.zeros_like(V0); [np.add.at(vn, tri[skin][:, k], fn_) for k in range(3)]
for _ in range(8): vn[idx] = np.stack([vn[list(nb[v])].mean(0) for v in idx])   # smooth offset direction (the crease's own normals are the defect)
vn /= np.linalg.norm(vn, axis=1, keepdims=True) + 1e-12
for _ in range(int(fa('it', 30))):
    m = np.stack([V[list(nb[v])].mean(0) for v in idx]); dl = m - V[idx]; V[idx] += lam * (dl * vn[idx]).sum(1, keepdims=True) * vn[idx]   # along the normal only: no tangential drift
    d = V[idx] - V0[idx]; l = np.linalg.norm(d, axis=1, keepdims=True); V[idx] = V0[idx] + d * np.minimum(1, cap / np.maximum(l, 1e-12))
_, ang1 = creases(V, 0); mv = np.linalg.norm(V - V0, axis=1) * 1000
st['Vb'] = V.astype(st['Vb'].dtype); np.savez(pf, **st)
big = np.nonzero(mv > 1.0)[0]; print('NOSEFAIR23 verts moved > 1 mm:', [(int(v), V0[v].round(4).tolist(), round(float(mv[v]), 2), round(float(((V[v] - V0[v]) * 1000)[2]), 2)) for v in big])
print('NOSEFAIR23', TAG, 'crease edges', len(ce), 'verts', len(idx), 'moved mm p50/max', np.percentile(mv[idx], 50).round(2), mv.max().round(2), 'strip dihedral max / >60 before', ang0.max().round(0), int((ang0 > 60).sum()), 'after', ang1.max().round(0), int((ang1 > 60).sum()))
