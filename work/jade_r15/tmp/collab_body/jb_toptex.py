# clean crop-top texture: the drawing's black (BGR 30,27,27 lifted to 40 so the knit reads under light) with fine vertical rib knit
# (rib pitch 4 mm around the body) and a darker hem / neck band edge; no projection smears. usage: jb_toptex.py TOP.npz OUT.png [N=1024]
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tools')); import bake
G = np.load(sys.argv[1]); OUT = sys.argv[2]; N = int(dict(a.split('=') for a in sys.argv[3:]).get('N', 1024))
V, F, UV = G['V'], G['F'], G['UV']; Tp = UV.copy(); Tp[..., 1] = 1 - Tp[..., 1]; Tp = Tp * N
pix, tri, w = bake.raster2d(Tp, N, N); P = (V[F[tri]] * w[..., None]).sum(1)
ang = np.arctan2(P[:, 0], -P[:, 1]); r = np.hypot(P[:, 0], P[:, 1]); arc = ang * r
rib = 0.5 + 0.5 * np.sin(2 * np.pi * arc / 0.004)
zmin, zmax = P[:, 2].min(), P[:, 2].max(); band = ((P[:, 2] < zmin + 0.012) | (P[:, 2] > zmax - 0.012)).astype(float)
val = float(dict(a.split('=') for a in sys.argv[3:]).get('base', 26)) * (0.86 + 0.22 * rib) * (1 - 0.15 * band)
img = np.zeros(N * N, np.float32); cov = np.zeros(N * N, np.float32); img[pix] = val; cov[pix] = 1
img = bake.pullpush(np.repeat(img.reshape(N, N, 1), 3, 2), cov.reshape(N, N))
out = img * (np.array([1.0, 0.93, 0.93]) [None, None])
cv2.imwrite(OUT, np.clip(out, 0, 255).astype(np.uint8)); print('TOPTEX', OUT)
