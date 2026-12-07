"""Fit garment shapes to the drawn garment silhouettes at the solved body cameras (xcc, CPU).
usage: gfit.py GARMENTS.npz GARMENT_NAME CLASS OUT.npz [hem|sleeve|legs ...]
Deformation (rest pose) = symmetric Gaussian-RBF normal offsets (mirrored control pairs) + optional length terms:
  hem     : drop the bottom edge (verts within 6 cm of the lowest ring move down, linear falloff)
  sleeve  : extend sleeve ends along the arm (verts within 5 cm of each sleeve end, |x| > 0.17 m)
Loss per panel (half res): model-on-background + drawn-class-not-covered, normalised by drawn class area; panel weights
front 1, 3/4 .7, profile .25 (fuller profile accepted by Jade), back 1; + small L2 on offsets."""
import sys, json, numpy as np, cv2
from scipy.optimize import minimize
from scipy.cluster.vq import kmeans2
import glbpose as g
from camlib import cam_axes, raster, TGT

G = np.load(sys.argv[1]); name = sys.argv[2]; CLS = int(sys.argv[3]); out = sys.argv[4]; extras = sys.argv[5:]
cam = json.load(open(__import__('os').environ.get('XCC_CAM', 'xcc_cam2.json'))); seg = np.load('seg_body_turn.npz')['cls']
D = g.load('../../build/p29x1.glb', meshes=['Body'])
V0 = G[name+'/V']; F = G[name+'/F']; Wd = G[name+'/Wdense']


def vnormals(V, F):
    n = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); N = np.zeros_like(V)
    for k in range(3): np.add.at(N, F[:, k], n)
    return N/np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)


N0 = vnormals(V0, F)
# symmetric control points
rng = np.random.default_rng(0)
half = V0[V0[:, 0] >= 0]
K = 14
C, _ = kmeans2(half, K, seed=1, minit='++')
Cm = C*np.array([-1, 1, 1])
sig = 0.06
Phi = np.exp(-np.linalg.norm(V0[:, None]-C[None], axis=2)**2/(2*sig**2)) + np.exp(-np.linalg.norm(V0[:, None]-Cm[None], axis=2)**2/(2*sig**2))
Phi /= np.maximum(Phi.sum(1, keepdims=True), 1e-3)   # partition of unity -> offsets in metres
# length terms
ymin = V0[:, 1].min()
hemw = np.clip(1 - (V0[:, 1]-ymin)/0.06, 0, 1) if 'hem' in extras else np.zeros(len(V0))
if 'sleeve' in extras:
    ax = np.abs(V0[:, 0]); xe = ax.max()
    slw = np.clip(1 - (xe-ax)/0.05, 0, 1)*(ax > 0.17)
else:
    slw = np.zeros(len(V0))
npar = K + int('hem' in extras) + int('sleeve' in extras) + 4*int('affine' in extras)
# affine (boots): per-side scale about the boot's own ground-centre (symmetric): sx, sy, sz (log) + z shift
side = np.sign(V0[:, 0]); ctr = {sd: np.r_[V0[side == sd][:, 0].mean(), V0[:, 1].min(), V0[side == sd][:, 2].mean()] for sd in (-1, 1)}
CT = np.array([ctr[1] if sd > 0 else ctr[-1] for sd in side])


def deform(p):
    off = Phi @ p[:K]
    V = V0 + off[:, None]*N0
    k = K
    if 'hem' in extras: V = V + np.outer(hemw*p[k], [0, -1, 0]); k += 1
    if 'sleeve' in extras:
        sx = np.sign(V0[:, 0]); V = V + np.outer(slw*p[k], [1, 0, 0])*sx[:, None]; k += 1
    if 'affine' in extras:
        V = CT + (V-CT)*np.exp(p[k:k+3]) + np.array([0, 0, p[k+3]]); k += 4
    return V


panels = []
for r in cam:
    x0, x1 = r['crop']; sc = 0.5
    shp = (int(seg.shape[0]*sc), int((x1-x0)*sc))
    S = cv2.resize(seg[:, x0:x1], shp[::-1], interpolation=cv2.INTER_NEAREST)
    pose = r['shot']['pose']
    Sm = g.bone_mats(D, pose)
    M = np.einsum('nj,jab->nab', Wd/np.maximum(Wd.sum(1, keepdims=True), 1e-9), Sm)
    xa, ya = cam_axes(r['yaw'], r['pitch'], r['roll'])
    cx, cy = r['cx']-x0, r['cy']
    w = {0: 1.0, 1: .7, 2: .25, 3: 1.0}[r['panel']]
    panels.append(dict(S=S, M=M, xa=xa, ya=ya, cx=cx, cy=cy, s=r['px_per_m'], shp=shp, sc=sc, w=w,
                       drawn=(S == CLS), bg=(S == 0), n=max((S == CLS).sum(), 1)))


def loss(p, full=False):
    V = deform(p); Vh = np.c_[V, np.ones(len(V))]
    L = 0; info = {}
    for P in panels:
        Vp = np.einsum('nab,nb->na', P['M'], Vh)[:, :3] - TGT
        uv = np.c_[P['cx'] + P['s']*(Vp @ P['xa']), P['cy'] - P['s']*(Vp @ P['ya'])]
        m = raster(uv, F, P['shp'], P['sc'])
        e = ((m & P['bg']).sum() + (P['drawn'] & ~m).sum())/P['n']
        L += P['w']*e
        if full: info[len(info)] = dict(err=round(float(e), 4), iou=round(float((m & P['drawn']).sum()/max((m | P['drawn']).sum(), 1)), 3))
    L += 2.0*np.mean(p[:K]**2)/0.02**2*0.01
    return (L, info) if full else L


p0 = np.zeros(npar)
L0, i0 = loss(p0, True); print('start', round(L0, 4), i0, flush=True)
bnds = [(-0.04, 0.08)]*K + [(-0.02, 0.12)]*(npar-K-4*int('affine' in extras)) + [(0, 0.5), (0, 0.3), (0, 0.4), (-0.03, 0.03)]*int('affine' in extras)
r = minimize(loss, p0, method='Powell', bounds=bnds, options=dict(maxiter=6000, xtol=1e-4, ftol=1e-5, direc=np.eye(npar)*0.01))
L1, i1 = loss(r.x, True); print('end', round(L1, 4), i1, 'params', np.round(r.x, 4).tolist(), flush=True)
np.savez(out, V=deform(r.x), params=r.x, C=C, start=L0, end=L1)
json.dump(dict(start=float(L0), end=float(L1), start_panels=i0, end_panels=i1, params=r.x.tolist(), extras=extras),
          open(out.replace('.npz', '.json'), 'w'), indent=1)
