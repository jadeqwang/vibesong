# jacket trims as modelled pieces with real thickness (coordinator 12-08): shoulder epaulettes (4 mm slab, button at the collar end),
# stand-collar front tab across the throat with its button (drawing: white tab between the headphone cups), silver zip tapes along
# both open front edges. Laid on the fitted jacket by ray casting; weights copied from the nearest jacket vertex.
# usage: jb_trims.py JACKET.npz BODY.npz OUT.npz OUT.png [k=v]
import sys, os, numpy as np, trimesh, cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tools')); import garm, cam, silfit as sf
from scipy.spatial import cKDTree
JN, BN, OUT, PNG = sys.argv[1:5]; P = dict(open0=212, open1=265, hem=0.983, ep_w=0.032, ep_t=0.004, tab_z0=1.300, tab_z1=1.330, zip_w=0.006, ep_dy=0.0)
for kv in sys.argv[5:]: k, v = kv.split('='); P[k] = float(v)
J = np.load(JN); JV, JF = J['V'], J['F'].astype(int); B = np.load(BN)
I = trimesh.ray.ray_triangle.RayMeshIntersector(trimesh.Trimesh(JV, JF, process=False))
WHITE, DARK, ZIP = (0.15, 0.5), (0.45, 0.5), (0.8, None)          # atlas u centres; zip v = z mapping (teeth)
Vs, Fs, UVs = [], [], []
def add(V, F, UV):
    o = sum(len(v) for v in Vs); Vs.append(np.asarray(V, float)); Fs.append(np.asarray(F) + o); UVs.append(np.asarray(UV, float))
def hit(org, d):
    loc, ri, ti = I.intersects_location(org, d, multiple_hits=False)
    out = np.full((len(org), 3), np.nan); out[ri] = loc; return out
def slab(Pg, Ng, t, uvf):
    """Pg/Ng (nu, nv, 3) surface grid + outward normals -> closed slab of thickness t (top sheet, walls)"""
    nu, nv = Pg.shape[:2]; top = Pg + Ng * t; bot = Pg + Ng * 0.0005
    V = np.r_[top.reshape(-1, 3), bot.reshape(-1, 3)]; idx = np.arange(nu * nv).reshape(nu, nv); off = nu * nv; F = []
    for i in range(nu - 1):
        for j in range(nv - 1):
            a, b, c, d = idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1]; F += [[a, b, c], [a, c, d]]
    ring = list(idx[:, 0]) + list(idx[-1, 1:]) + list(idx[::-1, -1][1:]) + list(idx[0, ::-1][1:-1])
    for k in range(len(ring)):
        a, b = ring[k], ring[(k + 1) % len(ring)]; F += [[a, b + off, b], [a, a + off, b + off]]
    add(V, F, uvf(V))
def disk(C, N, r, h, uv):
    N = N / np.linalg.norm(N); a = np.cross(N, [0, 0, 1.0]); a = a / (np.linalg.norm(a) + 1e-9) if np.linalg.norm(a) > 1e-6 else np.array([1.0, 0, 0])
    b = np.cross(N, a); k = 20; ang = np.arange(k) / k * 2 * np.pi; rim = C + r * (np.cos(ang)[:, None] * a + np.sin(ang)[:, None] * b)
    V = np.r_[rim, rim + N * h, [C + N * h * 1.15]]; F = []
    for i in range(k):
        j = (i + 1) % k; F += [[i, j, k + j], [i, k + j, k + i], [k + i, k + j, 2 * k]]
    add(V, F, np.tile(uv, (len(V), 1)))
def nrm_at(Pp):
    tm = trimesh.Trimesh(JV, JF, process=False); _, _, tid = trimesh.proximity.closest_point(tm, Pp); n = tm.face_normals[tid]
    cen = np.array([0, 0.01, 0]); s = np.sign(((Pp - cen)[:, :2] * n[:, :2]).sum(1) + 1e-9); s[np.abs(n[:, 2]) > 0.7] = np.sign(n[np.abs(n[:, 2]) > 0.7, 2])
    return n * s[:, None]
# --- epaulettes (on the shoulder seam = middle of the shoulder's depth): from the collar base out to the shoulder point, on the jacket top surface (ray from above)
for sx in (1, -1):
    xs = np.linspace(0.075, 0.165, 14) * sx; ws = np.linspace(-P['ep_w'] / 2, P['ep_w'] / 2, 5)
    y0 = np.zeros_like(xs)
    for i, x in enumerate(xs):                                   # shoulder ridge: y of the highest jacket point at this x
        m = np.abs(JV[:, 0] - x) < 0.006; mm = m & (JV[:, 2] > JV[m, 2].max() - 0.04); y0[i] = 0.5 * (JV[mm, 1].min() + JV[mm, 1].max()) + P['ep_dy']
    y0 = np.convolve(np.r_[y0[0], y0, y0[-1]], np.ones(3) / 3, 'valid')
    org = np.array([[x, y + w, 1.6] for x, y in zip(xs, y0) for w in ws]); Pg = hit(org, np.tile([0, 0, -1.0], (len(org), 1)))
    ok = ~np.isnan(Pg).any(1); Pg[~ok] = np.nan
    Pg = Pg.reshape(len(xs), len(ws), 3)
    if np.isnan(Pg).any(): Pg = np.where(np.isnan(Pg), np.nanmean(Pg, axis=1, keepdims=True), Pg)
    Ng = nrm_at(Pg.reshape(-1, 3)).reshape(Pg.shape); slab(Pg, Ng, P['ep_t'], lambda V: np.tile(WHITE, (len(V), 1)))
    c = Pg[2, 2]; disk(c + Ng[2, 2] * P['ep_t'], Ng[2, 2], 0.0045, 0.0025, DARK)
# --- collar front tab: ring band around the front of the neck between the collar fronts (drawn white tab + button)
zs = np.linspace(P['tab_z0'], P['tab_z1'], 5); angs = np.linspace(-0.75, 0.75, 17)       # radians about the neck, 0 = front
nz = B['V'][np.abs(B['V'][:, 2] - 0.5 * (P['tab_z0'] + P['tab_z1'])) < 0.01]; ncen = nz.mean(0)
Pg = np.zeros((len(angs), len(zs), 3)); Ng = np.zeros_like(Pg)
for i, a in enumerate(angs):
    d = np.array([np.sin(a), -np.cos(a), 0.0]); proj = ((nz - ncen) * d).sum(1); r = np.percentile(proj, 98) + 0.010
    for j, z in enumerate(zs): Pg[i, j] = [ncen[0] + r * d[0], ncen[1] + r * d[1], z]; Ng[i, j] = d
slab(Pg, Ng, 0.003, lambda V: np.tile(WHITE, (len(V), 1)))
disk(Pg[len(angs) // 2, 2] + Ng[len(angs) // 2, 2] * 0.003, Ng[len(angs) // 2, 2], 0.0045, 0.0025, DARK)
# --- zip tapes along the open front edges (from the hem to the collar), ray cast from the front
xo = [float(sf.px2world_h(P['open0'], 'front')), float(sf.px2world_h(P['open1'], 'front'))]
zz = np.linspace(P['hem'] + 0.003, 1.29, 90)
for x, sgn in ((xo[0], -1), (xo[1], 1)):
    ws = np.array([0.0015, 0.0015 + P['zip_w']]) * sgn
    org = np.array([[x + w, -0.5, z] for z in zz for w in ws]); Pg = hit(org, np.tile([0, 1.0, 0], (len(org), 1))).reshape(len(zz), 2, 3)
    good = ~np.isnan(Pg).any((1, 2)); Pg = Pg[good]
    if len(Pg) < 4: continue
    Ng = nrm_at(Pg.reshape(-1, 3)).reshape(Pg.shape)
    slab(Pg, Ng, 0.0018, lambda V: np.c_[np.full(len(V), ZIP[0]), (V[:, 2] - 0.98) / 0.32])
V = np.concatenate(Vs); F = np.concatenate(Fs); UV = np.concatenate(UVs)
_, nn = cKDTree(JV).query(V); W = J['W'][nn]
np.savez(OUT, V=V, F=F, UV=UV[F], W=W, names=J['names'])
# atlas: white | dark button | zip (silver tape, teeth every 2.5 mm along z: 0.32 m over 1024 px)
T = np.zeros((1024, 512, 3), np.float32); T[:, :200] = (227, 230, 236); T[:, 200:300] = (42, 40, 40)
zp = np.arange(1024)[:, None]; teeth = (np.sin(2 * np.pi * zp / (1024 * 0.0025 / 0.32)) > 0).astype(np.float32)
T[:, 300:] = np.array([150, 150, 156.0]) * (0.75 + 0.35 * teeth)[..., None]
cv2.imwrite(PNG, T.astype(np.uint8)); print('TRIMS', len(V), len(F))
