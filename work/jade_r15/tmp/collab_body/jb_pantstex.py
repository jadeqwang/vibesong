# clean pants texture (coordinator 12-08: no projected light/shadow smears): procedural navy twill x baked ambient occlusion (ray cast
# on the pants + body) x the drawing's STRUCTURE only (seams / pocket outlines = high-pass dark lines of the projected bake; straps
# orange and belt/buckles black = classified from the bake, recoloured to flat drawing palette).
# usage: jb_pantstex.py PANTS.npz BODY.npz BAKED.png OUT.png [step=4 rays=12]
import sys, os, numpy as np, cv2, trimesh
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tools')); import garm, bake
PN, BN, BK, OUT = sys.argv[1:5]; KW = dict(a.split('=') for a in sys.argv[5:]); STEP = int(KW.get('step', 4)); NR = int(KW.get('rays', 12))
NAVY = np.array([66, 50, 44.0]); ORANGE = np.array([58, 132, 238.0]); BLACK = np.array([30, 27, 27.0])   # BGR, drawing medians
G = np.load(PN); B = np.load(BN); V, F, UV = G['V'], G['F'], G['UV']; T = cv2.imread(BK).astype(np.float32); N = T.shape[0]
# --- AO per welded vertex (subsampled, then nearest-neighbour + smoothing)
key = garm.weld_key(V, 1e-5); K = key.max() + 1; Vk = np.zeros((K, 3)); Vk[key] = V; Fk = key[F]
n = garm.vnormals(Vk, Fk); tb = trimesh.Trimesh(B['V'], B['F'], process=False); cp, d, _ = trimesh.proximity.closest_point(tb, Vk)
n = np.where((((Vk - cp) * n).sum(1) < 0)[:, None], -n, n)                       # outward = away from the body
# AO by ray marching against a point cloud (cKDTree of pants + body verts): trimesh ray casting without embree used 8-20 GB here
from scipy.spatial import cKDTree as _KD
PC = np.r_[Vk, B['V']]; kd = _KD(PC); sub = np.arange(0, K, STEP); rng = np.random.default_rng(0); occ = np.zeros(len(sub))
steps = np.array([0.02, 0.03, 0.045, 0.065, 0.09, 0.12, 0.16, 0.2])
for k in range(NR):
    dv = rng.normal(size=(len(sub), 3)); dv /= np.linalg.norm(dv, axis=1, keepdims=True); dv = np.where(((dv * n[sub]).sum(1) < 0)[:, None], -dv, dv)
    hitk = np.zeros(len(sub), bool)
    for st in steps:
        q = Vk[sub] + n[sub] * 0.004 + dv * st; d, _ = kd.query(q, distance_upper_bound=0.0045 + 0.03 * st); hitk |= np.isfinite(d)
    occ += hitk
ao_s = 1 - occ / NR
from scipy.spatial import cKDTree
_, nn = cKDTree(Vk[sub]).query(Vk); ao = ao_s[nn]; ao = garm.laplace(np.c_[ao, ao, ao], Fk, 6, 0.5)[:, 0] if False else ao
A = garm.adjacency(Fk, K); deg = np.asarray(A.sum(1)).ravel()
for _ in range(30): ao = 0.5 * ao + 0.5 * (A @ ao) / np.maximum(deg, 1)
print('AO mean', round(float(ao.mean()), 3), 'min', round(float(ao.min()), 3))
# --- per-texel AO via UV raster
Tp = UV.copy(); Tp[..., 1] = 1 - Tp[..., 1]; Tp = Tp * N; pix, tri, w = bake.raster2d(Tp, N, N)
aot = np.ones(N * N, np.float32); aot[pix] = (ao[Fk[tri]] * w).sum(1)
cov = np.zeros(N * N, np.float32); cov[pix] = 1
aot = bake.pullpush(np.repeat(aot.reshape(N, N, 1), 3, 2), cov.reshape(N, N))[..., 0]
# --- per-texel 3D position + outward normal -> parametric details (tools/pdetail.py), nothing projected from the drawing
nv = n[key] if False else None
Pt = np.zeros((N * N, 3), np.float32); Nt = np.zeros((N * N, 3), np.float32)
Pt[pix] = (V[F[tri]] * w[..., None]).sum(1); nk = n[Fk[tri]]; Nt[pix] = (nk * w[..., None]).sum(1)
Nt /= np.maximum(np.linalg.norm(Nt, axis=1, keepdims=True), 1e-9)
import pdetail as pd
SJ = KW.get('straps', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'garm/straps.json'))
lab = np.zeros(N * N, np.int8); edge = np.ones(N * N, np.float32); ins = np.zeros(N * N, bool); bd = -np.ones(N * N); fd = np.ones(N * N)
l2, e2 = pd.bands(Pt[pix], Nt[pix], pd.load(SJ)); lab[pix] = l2; edge[pix] = e2
i2, b2, f2 = pd.pockets(Pt[pix], Nt[pix]); ins[pix] = i2; bd[pix] = b2; fd[pix] = f2
lab = lab.reshape(N, N); edge = edge.reshape(N, N); bd = bd.reshape(N, N); fd = fd.reshape(N, N)
zt = Pt[:, 2].reshape(N, N)
belt = zt > 0.945
line = lambda dist, w: np.exp(-(dist / w) ** 2)
lines = np.zeros((N, N), np.float32)
lines = np.maximum(lines, 0.8 * line(bd, 0.0012) * (bd > -0.004))                               # pocket outline seam
lines = np.maximum(lines, 0.55 * line(bd - 0.004, 0.0006) * (bd > 0))                           # top-stitch inside the pocket edge
flapline = (bd > 0) & (np.abs(fd) < 0.004); lines = np.maximum(lines, 0.85 * line(fd, 0.0013) * (bd > 0))
lines = np.maximum(lines, 0.5 * np.clip(1 - fd / 0.012, 0, 1) * (fd > 0) * (bd > 0) * 0.6)      # flap shadow
lines = lines * (lab == 0)                                                                     # straps lie over the pocket seams
lines = np.maximum(lines, 0.6 * line(edge, 0.0009) * (lab > 0))                                 # strap edge stitch
lines = np.maximum(lines, 0.7 * line(zt - 0.945, 0.0012))                                      # belt edge
hi = np.zeros((N, N), np.float32)
# buckle: black frame with a lighter centre bar
yy, xx = np.mgrid[0:N, 0:N]; tw = 0.5 + 0.5 * np.sin(2 * np.pi * (xx + yy) / 3.2); noise = cv2.GaussianBlur(rng.normal(size=(N, N)).astype(np.float32), (0, 0), 0.8)
fab = 1 + 0.05 * (tw - 0.5) + 0.03 * noise
base = np.where((lab == 2)[..., None], BLACK, np.where((lab == 1)[..., None], ORANGE, np.where(belt[..., None], BLACK, NAVY)))
hi = np.where(lab == 2, 0.6 * line(edge + 0.002, 0.0008), 0)
out = base * (fab * (0.72 + 0.28 * aot) * (1 - 0.6 * lines) * (1 + hi))[..., None]
cv2.imwrite(OUT, np.clip(out, 0, 255).astype(np.uint8)); print('PANTSTEX', OUT, 'strap', round(float((lab == 1).mean()), 4), 'buckle', round(float((lab == 2).mean()), 4), 'pocket', round(float(ins.mean()), 4))
