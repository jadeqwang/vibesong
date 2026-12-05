# lidwrap.py TAG : r2 lid geometry. Every skin vertex near an eye that lies inside (or within MARGIN of) the eyeball surface, for ANY of the fitted per-view gazes,
# is pushed out along the eyeball's surface normal to MARGIN outside it; the push is spread harmonically over 3 vertex rings so the lid stays smooth.
# Fixes the eyeball poking through the outer lid corner in 3/4 views (the fit hid it with skin colour baked on the eyeball). Edits Vb in build/TAG_fit.npz.
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
import geoclean, scipy.sparse as sp, scipy.sparse.linalg as spl
TAG = sys.argv[1]; MARGIN = float(os.environ.get('LIDMARGIN', '0.0005')); fp = f'{W15}/build/{TAG}_fit.npz'; st = dict(np.load(fp)); S = Scene(f'{W15}/build/r13d_base.npz')
V0, tri, A, N, _sk = geoclean.topo(); Vb = st['Vb'].astype(np.float64); ec = st['ec']
skin_v = np.unique(tri[S.tri_inner.cpu().numpy() < 0.5]); etri = S.etri.cpu().numpy(); side = S.eye_side.cpu().numpy() > 0.5
gz = [k for k in st if k.startswith('gaze_')]
P_all = []; N_all = []
for k in gz:
    Ve = S.eyes(T(ec), T(st['es']), T(st[k])).cpu().numpy(); fnm = np.cross(Ve[etri[:, 1]] - Ve[etri[:, 0]], Ve[etri[:, 2]] - Ve[etri[:, 0]]); vn = np.zeros_like(Ve)
    for j in range(3): np.add.at(vn, etri[:, j], fnm)
    vn /= np.linalg.norm(vn, axis=1, keepdims=True) + 1e-12
    for e in range(2):   # orient normals outwards (away from the eye's own centroid)
        m = side if e == 0 else ~side; c = Ve[m].mean(0); s_ = np.sign(((Ve[m] - c) * vn[m]).sum(1).mean()); vn[m] *= s_
    # dense samples on the eye triangles (barycentric grid) with interpolated normals
    bs = np.array([(a, b_, 1 - a - b_) for a in np.linspace(0, 1, 7) for b_ in np.linspace(0, 1, 7) if a + b_ <= 1 + 1e-9])
    P_all.append(np.einsum('kj,tjd->tkd', bs, Ve[etri]).reshape(-1, 3)); N_all.append(np.einsum('kj,tjd->tkd', bs, vn[etri]).reshape(-1, 3))
P_all = np.concatenate(P_all); N_all = np.concatenate(N_all); N_all /= np.linalg.norm(N_all, axis=1, keepdims=True) + 1e-12
from scipy.spatial import cKDTree
kd = cKDTree(P_all); near = skin_v[np.min([np.linalg.norm(Vb[skin_v] - ec[e], axis=1) for e in range(2)], 0) < float(os.environ.get("LIDNEAR", "0.035"))]; near = near[Vb[near, 1] < ec[:, 1].max() + float(os.environ.get("LIDYMAX", "1"))]   # LIDYMAX: keep the push off the brows
push = np.zeros_like(Vb); hit = np.zeros(len(Vb), bool)
for it in range(3):
    d, j = kd.query(Vb[near] + push[near], k=8); sd = ((Vb[near][:, None] + push[near][:, None] - P_all[j]) * N_all[j]).sum(2)   # signed distance along the local eye normal
    w = np.exp(-(d / (d[:, :1] + 1e-5)) ** 2); sdm = (sd * w).sum(1) / w.sum(1); nm = (N_all[j] * w[..., None]).sum(1); nm /= np.linalg.norm(nm, axis=1, keepdims=True)
    need = np.clip(MARGIN - sdm, 0, float(os.environ.get("LIDMAXPUSH", "0.004"))) * (d[:, 0] < float(os.environ.get("LIDD", "0.004"))); push[near] += need[:, None] * nm; hit[near] |= need > 0
print('LIDWRAP', TAG, 'skin verts pushed', int(hit.sum()), 'max push mm %.2f' % (np.linalg.norm(push, axis=1).max() * 1000), flush=True)
# harmonic spread: pushed verts fixed, zone = 3 rings around them, zero at the zone border
zone = geoclean.grow(hit, A, 3); free = zone & ~hit; fi = np.nonzero(free)[0]; L = sp.diags(np.asarray(A.sum(1)).ravel()) - A
Lff = L[fi][:, fi].tocsc(); rhs = -L[fi][:, np.nonzero(hit)[0]] @ push[hit]
D = push.copy(); D[fi] = np.stack([spl.spsolve(Lff, rhs[:, c]) for c in range(3)], 1)
Vb = Vb + D; st['Vb'] = Vb.astype(st['Vb'].dtype); np.savez(fp, **st)
