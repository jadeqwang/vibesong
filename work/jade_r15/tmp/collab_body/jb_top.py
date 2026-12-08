# black crop top: MakeHuman "toigo_turtleneck_halter_top" (CC0, MRT) fitted by MPFB, cropped at the drawn hem (front row 361 -> z 1.054),
# turtleneck kept (drawn mock neck to row 202 -> z 1.35), pushed outside body + neck top. usage: jb_top.py RIG RIGBODY BODY OUT [k=v]
import sys, os, json, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tools'))
import garm
RIG, RB, BODY, OUT = sys.argv[1:5]; P = dict(idx=2, hem=1.054, clear=0.004, neck=1.35, fall=0.05)
for kv in sys.argv[5:]: k, v = kv.split('='); P[k] = float(v)
R = np.load(RIG); rb = json.load(open(RB)); V, F, UV, W = garm.placed(R, int(P['idx']), rb); UV = UV if UV.ndim == 3 else UV[F]
V, F, UV, W = garm.subdivide(V, F, UV, W); V = garm.laplace(V, F, 4, 0.5, mu=-0.53)
keep = V[F].mean(1)[:, 2] > P['hem']; V, F, UV, used = garm.crop(V, F, UV, keep); W = W[used]
key = garm.weld_key(V, 1e-5); bev = np.unique(garm.boundary_edges(key[F])); onb = np.isin(key, bev) & (np.abs(V[:, 2] - P['hem']) < 0.03)
V[onb, 2] = P['hem']
# turtleneck up to the drawn height all round (library ring: front 1.324, sides 1.34, back 1.354; drawn front row 201 -> 1.35):
# neck-ring boundary verts lifted to P['neck'], the band below follows with a linear falloff over P['fall'] (by angle around the neck)
key = garm.weld_key(V, 1e-5); bev = np.unique(garm.boundary_edges(key[F])); Vk = np.zeros((key.max() + 1, 3)); Vk[key] = V
ring = bev[(Vk[bev, 2] > 1.31) & (np.abs(Vk[bev, 0]) < 0.05)]; ra = np.arctan2(Vk[ring, 0], -Vk[ring, 1]); o = np.argsort(ra)
ra, rz = ra[o], Vk[ring, 2][o]; lift_r = np.clip(P['neck'] - rz, 0, None)
va = np.arctan2(V[:, 0], -V[:, 1]); lift = np.interp(va, ra, lift_r, period=2 * np.pi); zr = np.interp(va, ra, rz, period=2 * np.pi)
w = np.clip(1 - (zr - V[:, 2]) / P['fall'], 0, 1) * (np.abs(V[:, 0]) < 0.07) * (V[:, 2] > 1.2)
V[:, 2] += lift * w; print('neck lift mm max', round(float(lift_r.max() * 1000), 1))
B = np.load(BODY); BV = np.r_[B['V'], B['NT_V']]; BF = np.r_[B['F'], B['NT_F'] + len(B['V'])]; npush = 0
for it in range(3):
    V, n = garm.push_out(V, BV, BF, P['clear'], 0.06); npush += n
    if it < 2: V = garm.laplace(V, F, 1, 0.3)
np.savez(OUT, V=V, F=F, UV=UV, W=W, names=R['names'])
print('TOP', len(V), len(F), 'pushed', npush, 'z', V[:, 2].min().round(3), V[:, 2].max().round(3))
