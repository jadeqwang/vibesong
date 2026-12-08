# chunky layered "dad sneaker" sole as a real modelled piece (coordinator 12-08: greyer, chunkier, layered, like the drawn profile
# shoe): drawn profile (1.87 mm/row) = thin black outsole ~6-7 mm with lugs rising into the midsole + off-white midsole ~40 mm.
# Each shoe's footprint = convex hull of its lowest 30 mm, offset outward; the sole bottom follows the scan's own bottom curve (toe
# spring); the upper is lifted by LIFT so its old thin sole sits inside the new one. Side wall: rounded bottom edge, slight midsole
# bulge, one horizontal groove (layer line). UV u = arc around the outline, v = height -> atlas painted analytically.
# usage: jb_shoe3.py SHOES_IN.npz SHOES_OUT.npz SOLE_OUT.npz SOLE_OUT.png [H=0.044 lift=0.026 K=160]
import sys, numpy as np, cv2
from scipy.spatial import ConvexHull, cKDTree
IN, OUT, SOUT, SPNG = sys.argv[1:5]; P = dict(H=0.044, lift=0.026, K=160, out=0.004, black=0.007, groove=0.027)
for kv in sys.argv[5:]: k, v = kv.split('='); P[k] = float(v)
G = dict(np.load(IN)); V = G['V'].copy(); zmin = V[:, 2].min(); K = int(P['K']); H = P['H']
# wall profile: (height fraction of H or absolute m, outward offset m)
LV = [(0.0, -0.002), (0.0015, 0.0005), (0.004, 0.0025), (P['black'], 0.0035), (P['black'] + 0.0015, 0.004), (0.016, 0.0048),
      (P['groove'] - 0.002, 0.0046), (P['groove'], 0.0030), (P['groove'] + 0.002, 0.0044), (H - 0.006, 0.0040), (H - 0.002, 0.0030), (H, 0.0010)]
Vs, Fs, UVs = [], [], []
for s in (1, -1):
    m = np.sign(V[:, 0]) == s; v = V[m]; low = v[v[:, 2] < zmin + 0.03]
    hull = ConvexHull(low[:, :2]); poly = low[hull.vertices, :2]
    # resample the hull to K points evenly by arc length (counter-clockwise from ConvexHull)
    seg = np.r_[poly, poly[:1]]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(seg, axis=0), axis=1))]
    t = np.arange(K) / K * L[-1]; ring = np.stack([np.interp(t, L, seg[:, 0]), np.interp(t, L, seg[:, 1])], 1)
    c = ring.mean(0); nrm = ring - c; nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
    # smooth outward normals of the polygon (edge normals averaged)
    tg = np.roll(ring, -1, 0) - np.roll(ring, 1, 0); en = np.stack([tg[:, 1], -tg[:, 0]], 1); en /= np.linalg.norm(en, axis=1, keepdims=True)
    en = np.where(((en * nrm).sum(1) < 0)[:, None], -en, en)
    # local bottom of the scan (toe spring) under each outline point
    tr = cKDTree(v[:, :2]); bot = np.array([v[tr.query_ball_point(p, 0.02), 2].min() if tr.query_ball_point(p, 0.02) else zmin for p in ring])
    bot = np.convolve(np.r_[bot[-3:], bot, bot[:3]], np.ones(7) / 7, 'valid')
    rows = []
    for h, o in LV:
        o2 = o + P['out']; xy = ring + en * o2; rows.append(np.c_[xy, bot + h])
    W = np.stack(rows)                                   # (nl, K, 3)
    nl = len(LV); base = sum(len(x) for x in Vs)
    # duplicate column 0 at the end for a UV seam
    W = np.concatenate([W, W[:, :1]], 1); Kc = K + 1
    idx = base + np.arange(nl * Kc).reshape(nl, Kc)
    a, b, cc, d = idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]
    F = np.r_[np.stack([a, b, cc], -1).reshape(-1, 3), np.stack([a, cc, d], -1).reshape(-1, 3)]
    u = np.tile(np.arange(Kc) / K, (nl, 1)) * 0.5 + (0.5 if s > 0 else 0.0); vv = np.repeat(np.array([h for h, _ in LV])[:, None] / H, Kc, 1)
    Vw = W.reshape(-1, 3); UVw = np.stack([u, vv], -1).reshape(-1, 2) * [1, 0.9]
    # caps: fan from the centre (bottom cap at the lowest ring, top cap at the top ring); UV in the black / white strips
    cb = np.r_[c, bot.mean() - 0.002]; ct = np.r_[c, bot.mean() + H]
    Vw = np.r_[Vw, [cb, ct]]; UVw = np.r_[UVw, [[0.25 + 0.5 * (s < 0), 0.01], [0.25 + 0.5 * (s < 0), 0.95]]]
    ib, it_ = base + nl * Kc, base + nl * Kc + 1
    kk = np.arange(K)
    Fb = np.stack([np.full(K, ib), idx[0, kk + 1], idx[0, kk]], 1); Ft = np.stack([np.full(K, it_), idx[-1, kk], idx[-1, kk + 1]], 1)
    F = np.r_[F, Fb, Ft]
    # orientation: make side faces point outward
    fv = Vw[F[:len(a.ravel()) * 2] - base]; fn = np.cross(fv[:, 1] - fv[:, 0], fv[:, 2] - fv[:, 0]); fc = fv.mean(1)
    if ((fn[:, :2] * (fc[:, :2] - c)).sum(1) < 0).mean() > 0.5: F = F[:, ::-1]
    Vs.append(Vw); Fs.append(F); UVs.append(UVw)
SV = np.concatenate(Vs); SF = np.concatenate(Fs); SUV = np.concatenate(UVs)
np.savez(SOUT, V=SV, F=SF, UV=SUV[SF])
# lift the upper
up = P.get('up', 1.25); zb = V[:, 2].min()                          # taller, chunkier upper (drawn toe box reaches the laces above the sole)
V2 = V.copy(); V2[:, 2] = zb + (V[:, 2] - zb) * up; G['V'] = V2 + np.array([0, 0, P['lift']]); np.savez(OUT, **G)
# atlas: u 0..1 (two halves = two shoes), v = height / H * 0.9 (bottom of image = v 0)
N = 1024; img = np.zeros((N, N, 3), np.float32)
uu = (np.arange(N) + 0.5) / N; vv = 1 - (np.arange(N) + 0.5) / N; Uu, Vv = np.meshgrid(uu, vv); h = Vv / 0.9 * H
ua = (Uu * 2) % 1                                                    # arc fraction around the outline of one shoe
lug = 0.006 * np.clip(np.cos(2 * np.pi * (ua * 7.0)), 0, 1) ** 3      # black lugs rising into the midsole (drawn dark sections)
black = h < P['black'] + lug
mid = np.array([222, 224, 228.0])                                    # off-white midsole (drawing ~220-235)
img[:] = mid * (0.94 + 0.06 * np.clip(h / H, 0, 1))[..., None]
img[np.abs(h - P['groove']) < 0.0012] *= 0.78                        # layer groove line
img[(h > P['black']) & (h < P['black'] + 0.0025) & ~black] *= 0.85   # contact shadow above the outsole
img[black] = (36, 36, 38)
img[Vv > 0.93] = mid                                                  # top cap
cv2.imwrite(SPNG, np.clip(img, 0, 255).astype(np.uint8))
print('SHOE3 sole', len(SV), len(SF), 'H', H, 'lift', P['lift'], 'upper z', G['V'][:, 2].min().round(3), G['V'][:, 2].max().round(3))
