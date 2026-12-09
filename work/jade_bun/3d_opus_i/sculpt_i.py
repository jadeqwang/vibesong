"""Bun i: start from h's hair (rebuilt with part marks) and
 1. compress the crown hair behind the frontal fold toward the skull, so the profile sweeps smoothly from the hairline
    back to the knot instead of reading as a flat-topped helmet;
 2. carry the upper crest loops back along the FRONT camera axis (front projection unchanged) so they ride over the ball;
 3. lift / enlarge the knot ball (core + back turns) so it rises as its own round ball above the crown line.
usage: sculpt_i.py [--key value ...] [--output out/hair_i.npz]"""
import argparse, json
from pathlib import Path
import numpy as np, trimesh
from scipy.ndimage import gaussian_filter, maximum_filter
from lib3d import cams, GLB, CORE, load_mesh
from hair_geometry import unit

ap = argparse.ArgumentParser()
ap.add_argument('--src', default='tmp/hair_h_re.npz')
ap.add_argument('--output', default='out/hair_i.npz')
for k, d in dict(t0=.030, zc0=.012, zc1=-.030, yc0=1.555, yc1=1.600, xs=.085,   # crown compression
                 lift=.012, back=.006, scale=1.10, sy=1.0,                       # knot
                 cr_y0=1.630, cr_y1=1.660, cr_depth=.060,                       # crest carry
                 sz=1.0, t1=-1., zt1=-.070, kr0=9., kr1=9., crest_w=1., kr_up=0., ox=0., oy=1.50, oz=-.01, dr0=.045, dr1=.090).items():
    ap.add_argument('--' + k, type=float, default=d)
p = ap.parse_args()
sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))

h = dict(np.load(p.src)); marks = json.load(open(p.src.replace('.npz', '_parts.json')))
part = np.zeros(len(h['V']), int); s = 0; names = [m[0] for m in marks]
for i, (n, e) in enumerate(marks): part[s:e] = i; s = e
P = lambda n: part == names.index(n)
V = h['V'].copy()
knot = P('core') | P('back_turns'); crest = P('crest')
crown = ~knot

# ---- skull radial distance from O
bv, bf = load_mesh(GLB(CORE), 'Body'); bf = bf[bv[bf][:, :, 1].min(1) > 1.25]
head = trimesh.Trimesh(bv, bf, process=False)
O = np.array([p.ox, p.oy, p.oz])
def skull_r(d):
    loc, idx, _ = head.ray.intersects_location(np.tile(O, (len(d), 1)), d, multiple_hits=True)
    r = np.zeros(len(d)); np.maximum.at(r, idx, np.linalg.norm(loc - O, axis=1)); return r
# direction grid (azimuth around y, elevation)
def ang(d): return np.arctan2(d[:, 0], -d[:, 2]), np.arcsin(np.clip(d[:, 1], -1, 1))
NA, NE = 120, 60
ag = np.linspace(-np.pi, np.pi, NA, endpoint=False); eg = np.linspace(-.3, np.pi / 2, NE)
A, E = np.meshgrid(ag, eg, indexing='ij')
dg = np.stack([np.cos(E) * np.sin(A), np.sin(E), -np.cos(E) * np.cos(A)], -1).reshape(-1, 3)
Rs_g = skull_r(dg).reshape(NA, NE)
Rs_g = np.where(Rs_g > 0, Rs_g, np.nan)
def grid_idx(a, e):
    ia = np.round((a + np.pi) / (2 * np.pi) * NA).astype(int) % NA
    ie = np.clip(np.round((e + .3) / (np.pi / 2 + .3) * (NE - 1)).astype(int), 0, NE - 1); return ia, ie
D = V - O; r = np.linalg.norm(D, axis=1); d = D / r[:, None]; a, e = ang(d); ia, ie = grid_idx(a, e)
Rs = Rs_g[ia, ie]
# current outer envelope of the crown hair per direction bin
Rc_g = np.zeros((NA, NE)); np.maximum.at(Rc_g, (ia[crown], ie[crown]), r[crown])
Rc_g = gaussian_filter(maximum_filter(Rc_g, size=3, mode='wrap'), 1.2, mode='wrap')
Rc = np.maximum(Rc_g[ia, ie], r)
# compression weight: behind the frontal fold, above the ear band, across the full head width
x, y, z = V.T
w = sm((p.zc0 - z) / (p.zc0 - p.zc1)) * sm((y - p.yc0) / (p.yc1 - p.yc0)) * (1 - sm((np.abs(x) - p.xs) / .03))
w *= crown & np.isfinite(Rs)
w = np.where(crest, w * p.crest_w, w)
Rs0 = np.nan_to_num(Rs, nan=0.)
thick = np.maximum(Rc - Rs0, 1e-4)
t_goal = p.t0 if p.t1 < 0 else p.t0 + (p.t1 - p.t0) * sm((p.zc1 - z) / (p.zc1 - p.zt1))
tgt = np.minimum(thick, t_goal)
k = 1 - w * (1 - tgt / thick)                           # shrink factor on height above skull
above = np.maximum(r - Rs0, 0)
rn = np.where(r > Rs0, Rs0 + above * k, r)
Vn = O + d * rn[:, None]

# ---- crest carry: upper loops slide back along the front camera axis
front = cams.cam('head_front').z
cw = crest * sm((y - p.cr_y0) / (p.cr_y1 - p.cr_y0))
Vn = Vn - (cw * p.cr_depth)[:, None] * front

# ---- knot: lift, push back and enlarge about its centroid (bottom seat kept by anchoring scale at the seat)
kc = V[knot].mean(0)
kv = V[knot] - kc
kv[:, 1] *= p.sy
kv[:, 2] *= p.sz
T = np.array([0, p.lift, -p.back])
kv = kv * p.scale
# soft spherize: pull loops that stick out beyond kr0 back toward a round ball (radius <= kr1)
rk = np.linalg.norm(kv, axis=1)
ny = np.clip(kv[:, 1] / np.maximum(rk, 1e-9), 0, 1) ** 2
kr1v = p.kr1 + p.kr_up * ny
rk2 = np.where(rk > p.kr0, p.kr0 + (kr1v - p.kr0) * np.tanh((rk - p.kr0) / np.maximum(kr1v - p.kr0, 1e-6)), rk)
kv *= (rk2 / np.maximum(rk, 1e-9))[:, None]
Vn[knot] = kc + kv + T
# drag the neighbouring hair with the knot so the swept locks stay seated (no gap / stalk)
dist = np.linalg.norm(Vn - kc, axis=1)
wk = (1 - sm((dist - p.dr0) / (p.dr1 - p.dr0))) * ~knot
Vn += wk[:, None] * T

h['V'] = Vn
mesh = trimesh.Trimesh(Vn, h['F'], process=False)
n = mesh.vertex_normals.copy(); n *= np.sign((n * h['N']).sum(1, keepdims=True) + 1e-10); h['N'] = n
h['flow'] = unit(h['flow'] - n * (n * h['flow']).sum(1, keepdims=True))
np.savez(p.output, **h)
Path(p.output.replace('.npz', '_parts.json')).write_text(json.dumps(marks))
kk = Vn[h['region'] == 4].mean(0)
Path(p.output.replace('.npz', '_knot.json')).write_text(json.dumps(dict(tilt=0, cy=float(kk[1]), cz=float(kk[2])), indent=2))
Path(p.output.replace('.npz', '_params.json')).write_text(json.dumps(vars(p), indent=1))
print('moved crown verts', int((w > .01).sum()), 'max drop mm', round(float((r - rn).max() * 1000), 1), 'knot top', round(float(Vn[knot, 1].max()), 3))
