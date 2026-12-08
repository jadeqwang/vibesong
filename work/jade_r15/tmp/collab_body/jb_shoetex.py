# sneaker texture for the side-split atlas (u/2 + side/2): the cleaned scan albedo (tools/jb_sk_tex.py, toned to the drawing's white)
# in both halves, plus the drawing's black outsole: texels within sole_h of the sole bottom -> dark (drawing BGR 38,38,38).
# usage: jb_shoetex.py SHOES_G.npz SCAN_TEX.png OUT.png [sole_h=0.014 (scales the drawn 19 mm layered sole) upper=0.93]
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tools')); import bake
G = np.load(sys.argv[1]); T = cv2.imread(sys.argv[2]); OUT = sys.argv[3]; KW = dict(a.split('=') for a in sys.argv[4:]); SH = float(KW.get('sole_h', 0.014))
N = T.shape[0]; half = cv2.resize(T, (N // 2, N), interpolation=cv2.INTER_AREA); tex = np.hstack([half, half]).astype(np.float32)
V, F, UV = G['V'], G['F'], G['UV']; Tp = UV.copy(); Tp[..., 1] = 1 - Tp[..., 1]; Tp = Tp * [N, N]
pix, tri, w = bake.raster2d(Tp, N, N); P = (V[F[tri]] * w[..., None]).sum(1)
zmin = V[:, 2].min(); h = P[:, 2] - zmin; flat = tex.reshape(-1, 3)
# layered chunky sole measured on the drawn profile shoe (1.9 mm/row): black outsole 0-8 mm, dark grey 8-13 mm, light grey 13-19 mm
layers = [(0.0, 38), (0.008 * SH / 0.014, 84), (0.013 * SH / 0.014, 145), (0.019 * SH / 0.014, None)]
for (z0, g), (z1, _) in zip(layers[:-1], layers[1:]):
    m = (h >= z0) & (h < z1)
    flat[pix[m]] = np.array([g, g, g + 1.0]) * (0.88 + 0.12 * flat[pix[m]] / 255)
up = h >= layers[-1][0]; flat[pix[up]] *= float(KW.get('upper', 0.93))      # drawn upper is grey-white (~190), not cream
sole = h < layers[-1][0]
# greyer layered upper (coordinator 12-08; drawn upper = light grey base with darker grey overlays): mudguard band just above the
# modelled sole (jb_shoe3: upper lifted, visible from h=mud0) and a toe-cap overlay; both soft-edged
mud0 = float(KW.get('mud0', 0)); 
if mud0 > 0:
    sm = lambda x, w: np.clip(x / w, 0, 1)
    band = sm(h - mud0, 0.001) * sm(mud0 + float(KW.get('mudh', 0.014)) - h, 0.002)
    yl = P[:, 1] - V[:, 1].min(); toe = sm(0.055 - yl, 0.01) * sm(mud0 + 0.05 - h, 0.01) * (h > mud0)
    heel = sm(yl - (V[:, 1].max() - V[:, 1].min() - 0.05), 0.01) * sm(mud0 + 0.045 - h, 0.01) * (h > mud0)
    g = np.maximum.reduce([band * 0.62, toe * 0.55, heel * 0.6])
    flat[pix] = flat[pix] * (1 - g[:, None]) + np.array([118, 116, 116.0]) * g[:, None] * (0.85 + 0.15 * flat[pix] / 255)
cv2.imwrite(OUT, np.clip(tex, 0, 255).astype(np.uint8)); print('SHOETEX', OUT, 'sole texels', int(sole.sum()))
