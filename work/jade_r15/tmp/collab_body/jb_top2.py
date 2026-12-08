# black fitted crop top v2 (coordinator 12-08: the library halter top read as a flat front plate with ragged sides): built from Jade's
# own body surface so it wraps the ribcage all round: body faces between the drawn hem (z 1.054) and the mock-neck height (1.35),
# arms excluded by skin weight, offset along the body normal (knit 3 mm, neck band 4.5 mm), straight hem / neck edges, rig weights
# copied from the body's own skin weights. usage: jb_top2.py RIG RIGBODY BODY OUT [hem= neck= clear=]
import sys, os, json, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tools')); import garm
from scipy.spatial import cKDTree
RIG, RB, BODY, OUT = sys.argv[1:5]; P = dict(hem=1.054, neck=1.35, clear=0.003, nclear=0.0045, arm=0.35)
for kv in sys.argv[5:]: k, v = kv.split('='); P[k] = float(v)
R = np.load(RIG); B = np.load(BODY); names = [str(n) for n in R['names']]
BV = np.r_[B['V'], B['NT_V']]; BF = np.r_[B['F'], B['NT_F'] + len(B['V'])]
_, nn = cKDTree(B['Ms']).query(BV); Wd = R['W'][nn].astype(float)                  # dense rig weights per body vert
armc = [i for i, n in enumerate(names) if any(n.startswith(s) for s in ('LeftArm', 'RightArm', 'LeftFore', 'RightFore', 'LeftHand', 'RightHand'))]
arm = Wd[:, armc].sum(1)
c = BV[BF].mean(1); keep = (c[:, 2] > P['hem'] - 0.004) & (c[:, 2] < P['neck'] + 0.004) & (arm[BF].mean(1) < P['arm'])
F0 = BF[keep]; u, F = np.unique(F0, return_inverse=True); F = F.reshape(-1, 3); V = BV[u].copy(); W = Wd[u]
# keep the one big torso component
from scipy.sparse.csgraph import connected_components
key = garm.weld_key(V, 1e-5); nc, lab = connected_components(garm.adjacency(key[F], key.max() + 1))
big = np.argmax(np.bincount(lab[key])); kf = lab[key[F[:, 0]]] == big; F = F[kf]
u2, F = np.unique(F, return_inverse=True); F = F.reshape(-1, 3); V = V[u2]; W = W[u2]
# subdivide once for smooth offset / straight edges
UV0 = np.zeros((len(F), 3, 2)); V, F, UV0, W = garm.subdivide(V, F, UV0, W)
n = garm.vnormals(V, F); ctr = np.array([0, V[:, 1].mean(), 0]); out = ((V - ctr) * n)[:, :2].sum(1) < 0
n[out] *= -1                                                                         # outward
off = np.where(V[:, 2] > 1.27, P['nclear'], P['clear']); V = V + n * off[:, None]
key = garm.weld_key(V, 1e-5); bev = np.unique(garm.boundary_edges(key[F])); onb = np.isin(key, bev)
hm = onb & (V[:, 2] < P['hem'] + 0.02); V[hm, 2] = P['hem']
nk = onb & (V[:, 2] > P['neck'] - 0.03) & (np.abs(V[:, 0]) < 0.08); V[nk, 2] = P['neck']
V = garm.laplace(V, F, 4, 0.5, mu=-0.53, fixed=np.flatnonzero(hm | nk))
for it in range(2): V, _ = garm.push_out(V, BV, BF, P['clear'] * 0.8, 0.05)
# cylindrical UVs (texture is procedural in 3D; atlas only needs to be continuous): seam at the back centre
ang = np.arctan2(V[:, 0], -V[:, 1]); u0 = (ang + np.pi) / (2 * np.pi); UV = np.stack([u0[F], ((V[F][..., 2] - P['hem']) / (P['neck'] - P['hem'] + 0.02))], -1)
wrap = (UV[..., 0].max(1) - UV[..., 0].min(1)) > 0.5; uu = UV[wrap, :, 0]; UV[wrap, :, 0] = np.where(uu < 0.5, uu + 1, uu)
UV[..., 0] /= 1.06; UV[..., 1] = np.clip(UV[..., 1], 0, 1) * 0.98 + 0.01
np.savez(OUT, V=V, F=F, UV=UV, W=W.astype(np.float32), names=R['names'])
print('TOP2', len(V), len(F), 'z', V[:, 2].min().round(3), V[:, 2].max().round(3), 'arm-excluded faces', int((~keep).sum()))
