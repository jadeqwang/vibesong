"""quickview.py OUT.png V.npy F.json [V2.npy F2.json ...] [--wire] [--box cx cz half] : fast lock-free QA render
(numpy z-buffer, orthographic, smooth Lambert with a side key light). Views: front, 35 deg, 90 deg (camera on +x side).
QV_YAWS env = comma list of yaw degrees. For iteration only."""
import sys, os, json, numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__)); from geom import tris, vnormals
args = sys.argv[1:]; wire = '--wire' in args; args = [a for a in args if a != '--wire']
box = None
if '--box' in args:
    i = args.index('--box'); box = [float(x) for x in args[i + 1:i + 4]]; args = args[:i] + args[i + 4:]
out = args[0]; meshes = [(np.load(args[k]), json.load(open(args[k + 1]))) for k in range(1, len(args), 2)]
S = 600; cx, cz, half = box if box else (0.0067, 1.40, 0.13)
yaws = [float(y) for y in os.environ.get('QV_YAWS', '0,35,90').split(',')]
L = np.array([0.5, -0.7, 0.5]); L /= np.linalg.norm(L)
panels = []
for yaw in yaws:
    a = np.radians(yaw); R = np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]])
    zb = np.full((S, S), np.inf); img = np.full((S, S, 3), 70.0)
    for mi, (V, F) in enumerate(meshes):
        T = tris(F); N = vnormals(V, F) @ R.T; P = (V - [cx, 0, 0]) @ R.T
        X = (P[:, 0] / half) * S / 2 + S / 2; Y = (cz - P[:, 2]) / half * S / 2 + S / 2; Z = P[:, 1]
        base = np.array([200, 200, 205.]) if mi == 0 else np.array([150, 110, 100.]) if mi == 1 else np.array([235, 235, 225.])
        for t in T:
            xs, ys = X[t], Y[t]
            x0, x1 = int(max(0, np.floor(xs.min()))), int(min(S - 1, np.ceil(xs.max()))); y0, y1 = int(max(0, np.floor(ys.min()))), int(min(S - 1, np.ceil(ys.max())))
            if x1 < x0 or y1 < y0: continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            d = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
            if abs(d) < 1e-12: continue
            l0 = ((ys[1] - ys[2]) * (gx - xs[2]) + (xs[2] - xs[1]) * (gy - ys[2])) / d
            l1 = ((ys[2] - ys[0]) * (gx - xs[2]) + (xs[0] - xs[2]) * (gy - ys[2])) / d; l2 = 1 - l0 - l1
            ins = (l0 >= 0) & (l1 >= 0) & (l2 >= 0)
            if not ins.any(): continue
            z = l0 * Z[t[0]] + l1 * Z[t[1]] + l2 * Z[t[2]]
            sub = zb[y0:y1 + 1, x0:x1 + 1]; m = ins & (z < sub)
            if not m.any(): continue
            n = l0[..., None] * N[t[0]] + l1[..., None] * N[t[1]] + l2[..., None] * N[t[2]]
            n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12
            sh = np.clip(-(n @ (R @ L * [1, 1, 1])) * 0.0 + np.abs(n @ (L @ R.T)) * 0.8 + 0.2, 0.15, 1.0)
            if wire and mi == 0: sh = np.where(np.minimum(np.minimum(l0, l1), l2) < 0.04, sh * 0.35, sh)
            sub[m] = z[m]; img[y0:y1 + 1, x0:x1 + 1][m] = base * sh[m][:, None]
    panels.append(Image.fromarray(img.clip(0, 255).astype(np.uint8)))
W = Image.new('RGB', (S * len(panels), S)); [W.paste(p, (S * i, 0)) for i, p in enumerate(panels)]; W.save(out); print('QV', out)
