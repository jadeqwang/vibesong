# sneaker texture for the side-split atlas (u/2 + side/2): the cleaned scan albedo (tools/jb_sk_tex.py, toned to the drawing's white)
# in both halves, plus the drawing's black outsole: texels within sole_h of the sole bottom -> dark (drawing BGR 38,38,38).
# usage: jb_shoetex.py SHOES_G.npz SCAN_TEX.png OUT.png [sole_h=0.014]
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tools')); import bake
G = np.load(sys.argv[1]); T = cv2.imread(sys.argv[2]); OUT = sys.argv[3]; KW = dict(a.split('=') for a in sys.argv[4:]); SH = float(KW.get('sole_h', 0.014))
N = T.shape[0]; half = cv2.resize(T, (N // 2, N), interpolation=cv2.INTER_AREA); tex = np.hstack([half, half]).astype(np.float32)
V, F, UV = G['V'], G['F'], G['UV']; Tp = UV.copy(); Tp[..., 1] = 1 - Tp[..., 1]; Tp = Tp * [N, N]
pix, tri, w = bake.raster2d(Tp, N, N); P = (V[F[tri]] * w[..., None]).sum(1)
zmin = V[:, 2].min(); sole = P[:, 2] < zmin + SH
flat = tex.reshape(-1, 3); flat[pix[sole]] = np.array([38, 38, 38.0]) * (0.85 + 0.15 * flat[pix[sole]] / 255)
cv2.imwrite(OUT, np.clip(tex, 0, 255).astype(np.uint8)); print('SHOETEX', OUT, 'sole texels', int(sole.sum()))
