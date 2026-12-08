# black crop top: MakeHuman "toigo_turtleneck_halter_top" (CC0, MRT) fitted by MPFB, cropped at the drawn hem (front row 361 -> z 1.054),
# turtleneck kept (drawn mock neck to row 202 -> z 1.35), pushed outside body + neck top. usage: jb_top.py RIG RIGBODY BODY OUT [k=v]
import sys, os, json, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tools'))
import garm
RIG, RB, BODY, OUT = sys.argv[1:5]; P = dict(idx=2, hem=1.054, clear=0.004)
for kv in sys.argv[5:]: k, v = kv.split('='); P[k] = float(v)
R = np.load(RIG); rb = json.load(open(RB)); V, F, UV, W = garm.placed(R, int(P['idx']), rb); UV = UV if UV.ndim == 3 else UV[F]
V, F, UV, W = garm.subdivide(V, F, UV, W); V = garm.laplace(V, F, 4, 0.5, mu=-0.53)
keep = V[F].mean(1)[:, 2] > P['hem']; V, F, UV, used = garm.crop(V, F, UV, keep); W = W[used]
key = garm.weld_key(V, 1e-5); bev = np.unique(garm.boundary_edges(key[F])); onb = np.isin(key, bev) & (np.abs(V[:, 2] - P['hem']) < 0.03)
V[onb, 2] = P['hem']
B = np.load(BODY); BV = np.r_[B['V'], B['NT_V']]; BF = np.r_[B['F'], B['NT_F'] + len(B['V'])]; npush = 0
for it in range(3):
    V, n = garm.push_out(V, BV, BF, P['clear'], 0.06); npush += n
    if it < 2: V = garm.laplace(V, F, 1, 0.3)
np.savez(OUT, V=V, F=F, UV=UV, W=W, names=R['names'])
print('TOP', len(V), len(F), 'pushed', npush, 'z', V[:, 2].min().round(3), V[:, 2].max().round(3))
