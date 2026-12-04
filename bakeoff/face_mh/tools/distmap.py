"""distmap.py WD CFG OUT.png: front view of the fitted head coloured by distance to the target surface (QA for folds)."""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(__file__)); from geom import *
from PIL import Image, ImageDraw
WD, CFG, OUT = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3]
V = np.load(os.path.join(WD, 'fit/Head_V.npy')); F = json.load(open(os.path.join(WD, 'Head_F.json'))); w = np.load(os.path.join(WD, 'fit/snap_w.npy'))
TV, TF = load_obj(CFG['target_obj']); s = Surface(TV, tris(TF)); C, _ = s.closest(V)
N = vnormals(TV, TF)
d = np.linalg.norm(C - V, axis=1) * 1e3
S = 800; cx, cz, half = 0.0067, 1.40, 0.09
im = Image.new('RGB', (S, S), (40, 40, 40)); dr = ImageDraw.Draw(im)
order = sorted(range(len(F)), key=lambda i: -V[F[i]][:, 1].mean())
for i in order:
    f = F[i]; q = V[f]; n = np.cross(q[1] - q[0], q[2] - q[0])
    if n[1] > 0: continue
    dd = d[f].mean(); ww = w[f].mean()
    col = (int(min(255, dd * 60)), int(255 * ww * 0.6), 80)
    dr.polygon([((x - cx) / half * S / 2 + S / 2, (cz - z) / half * S / 2 + S / 2) for x, y, z in q], fill=col, outline=(0, 0, 0))
im.save(OUT); print('max dist in face box mm', float(d[(np.abs(V[:, 0] - cx) < 0.05) & (np.abs(V[:, 2] - 1.38) < 0.06) & (V[:, 1] < 0)].max()))
