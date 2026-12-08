# real cargo-pocket and strap relief on the fitted pants: pockets bulge out of the outer leg (box pocket, ~11 mm, crisp 6 mm walls),
# flap overhang at the pocket top, straps raised 2.5 mm, buckles 5 mm. usage: jb_pantsdetail.py PANTS.npz BODY.npz STRAPS.json OUT.npz
import sys, os, numpy as np, trimesh
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tools')); import garm, pdetail as pd
PN, BN, SJ, OUT = sys.argv[1:5]; KW = dict(a.split('=') for a in sys.argv[5:]); DEP = float(KW.get('dep', 0.011))
G = dict(np.load(PN)); V, F = G['V'], G['F']; B = np.load(BN)
n = garm.vnormals(V, F); tb = trimesh.Trimesh(B['V'], B['F'], process=False); cp, _, _ = trimesh.proximity.closest_point(tb, V)
n = np.where((((V - cp) * n).sum(1) < 0)[:, None], -n, n)
ss = lambda x, w: np.clip(x / w, 0, 1) ** 2 * (3 - 2 * np.clip(x / w, 0, 1))
ins, bd, fd = pd.pockets(V, n)
d = DEP * ss(bd, 0.006) * (bd > 0)
flap = (bd > 0) & (fd < 0); d = d + 0.003 * flap * ss(-fd, 0.002)
lab, edge = pd.bands(V, n, pd.load(SJ))
d = d + np.where(lab == 2, float(KW.get('buck', 0.003)), np.where(lab == 1, float(KW.get('strap', 0.0015)), 0.0)) * ss(-edge, 0.003)   # xjb10: lower + softer (was 5/2.5 mm over 1.5 mm: spikes)
V2 = V + n * d[:, None]; G['V'] = V2
np.savez(OUT, **G)
print('PANTSDETAIL pocket verts', int(ins.sum()), 'strap', int((lab == 1).sum()), 'buckle', int((lab == 2).sum()), 'max d', round(float(d.max()), 4))
