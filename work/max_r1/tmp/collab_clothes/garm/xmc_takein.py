# Take in the shirt's ease (round 3c, coordinator: "puffy / blousy at the chest and sleeves vs the drawing's trim fit").
# T-space suit npz: every shirt vertex in the chest / waist band (z in [z_lo, z_hi], |x| < .22) and on the upper sleeve
# (|x| in [.22, sleeve_x1]) moves toward the T-proxy body along the body normal: gap' = c + (gap - c) * k for gap > c.
# The displacement is smoothed over the cloth graph (no creases); the collar/neck (z > z_hi) and roll band are untouched.
# usage: xmc_takein.py BODY_T.glb IN.npz OUT.npz [k=0.55 c=0.007 z_lo=0.98 z_hi=1.27 sleeve_x1=0.36]
import sys, json, numpy as np, trimesh
from scipy.sparse import csr_matrix
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/torso/tools'); from xmc_glb import GLB
BODY, IN, OUT = sys.argv[1:4]; KW = dict(a.split('=', 1) for a in sys.argv[4:])
K, C = float(KW.get('k', 0.55)), float(KW.get('c', 0.007)); ZL, ZH = float(KW.get('z_lo', 0.98)), float(KW.get('z_hi', 1.27)); SX = float(KW.get('sleeve_x1', 0.36))
g = GLB(BODY); pr = g.J['meshes'][0]['primitives'][0]
Pg = g.get(pr['attributes']['POSITION']).astype(float); G = np.stack([Pg[:, 0], -Pg[:, 2], Pg[:, 1]], 1)
gb = trimesh.Trimesh(G, g.get(pr['indices']).reshape(-1, 3), process=False)
S = dict(np.load(IN, allow_pickle=True)); X = S['X'].copy(); lab = S['lab']; SF = [list(map(int, f)) for f in S['SF']]
shirt = int(np.argmax([X[lab == c, 2].mean() for c in range(lab.max() + 1)]))
ax = np.abs(X[:, 0])
torso = (lab == shirt) & (X[:, 2] > ZL) & (X[:, 2] < ZH) & (ax < 0.22)
sleeve = (lab == shirt) & (ax >= 0.22) & (ax < SX)
sel = torso | sleeve
cp, d, t = trimesh.proximity.closest_point(gb, X[sel]); nrm = gb.face_normals[t]
gap = ((X[sel] - cp) * nrm).sum(1)
newgap = np.where(gap > C, C + (gap - C) * K, gap)
Dv = np.zeros_like(X); Dv[sel] = (newgap - gap)[:, None] * nrm
# feather: 0 at the band edges (z_lo / z_hi and the sleeve end) so nothing steps
fz = np.clip((X[:, 2] - ZL) / 0.04, 0, 1) * np.clip((ZH - X[:, 2]) / 0.04, 0, 1)
fz = np.where(sleeve, np.clip((SX - ax) / 0.04, 0, 1) * np.clip((ZH + 0.12 - X[:, 2]) / 0.04, 0, 1), fz)
Dv *= fz[:, None]
e = np.array([(a, b) for f in SF for a, b in zip(f, f[1:] + f[:1])]); n = len(X)
A = csr_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)); A = ((A + A.T) > 0).astype(float); deg = np.maximum(A.sum(1).A1, 1)[:, None]
for _ in range(4): Dv = 0.5 * Dv + 0.5 * (A @ Dv) / deg
X += Dv
info = dict(moved=int((np.linalg.norm(Dv, axis=1) > 5e-4).sum()), gap_med_mm_before=round(float(np.median(gap)) * 1000, 1),
            gap_p90_mm_before=round(float(np.percentile(gap, 90)) * 1000, 1), max_move_mm=round(float(np.linalg.norm(Dv, axis=1).max()) * 1000, 1))
S['X'] = X; S['takein_params'] = json.dumps(dict(k=K, c=C, z_lo=ZL, z_hi=ZH, sleeve_x1=SX))
np.savez(OUT, **S); print('TAKEIN', info)
