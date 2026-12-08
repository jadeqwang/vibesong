"""Tee texture: even out the bands along the bottom hem AND both sleeve hems (texels whose tee triangle lies within BAND m of a hem
boundary vertex, rest pose), where projtex inpainted jagged light/dark teeth (xcc_mb*). Low frequency -> the tee median luminance,
fine grain kept (lum / blur(lum)); hue kept.  usage: hemfix2.py GARMENTS.npz IN.png OUT.png [band=0.05] [sleeve_band=0.035]"""
import sys, numpy as np, cv2
from scipy.spatial import cKDTree
G = np.load(sys.argv[1]); im = cv2.imread(sys.argv[2]).astype(np.float32)
BAND = float(sys.argv[4]) if len(sys.argv) > 4 else 0.05; SB = float(sys.argv[5]) if len(sys.argv) > 5 else 0.035
V = G['suit04_tee/V']; F = G['suit04_tee/F']; VT = G['suit04_tee/VT']; FT = G['suit04_tee/FT']; H, W = im.shape[:2]
E = np.sort(np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]], 1); u, c = np.unique(E, axis=0, return_counts=True); bv = np.unique(u[c == 1])
hem = bv[V[bv, 1] < 1.0]; slv = bv[(V[bv, 1] >= 1.0) & (np.abs(V[bv, 0]) > 0.15)]
dh = cKDTree(V[hem]).query(V[F].mean(1))[0]; ds = cKDTree(V[slv]).query(V[F].mean(1))[0]
wf = np.maximum(np.clip(1-dh/BAND, 0, 1), np.clip(1-ds/SB, 0, 1))
wt = np.zeros((H, W), np.float32)
for f, ft, ww in zip(F, FT, wf):
    if ww <= 0: continue
    q = np.c_[VT[ft, 0]*W, (1-VT[ft, 1])*H].astype(np.int32); m = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(m, q, 1)
    wt[m > 0] = np.maximum(wt[m > 0], ww)
wt = np.clip(wt*2.0, 0, 1)   # full strength over the inner half of the band, fading out over the outer half
lum = im.mean(2); isl = lum > 4; med = np.median(lum[isl & (wt == 0)])
hp = np.clip(lum/np.maximum(cv2.GaussianBlur(lum, (0, 0), 6), 1e-3), 0.85, 1.15)
w = cv2.GaussianBlur(wt, (0, 0), 2)
r = np.where(isl, (1-w)+w*(med*hp)/np.maximum(lum, 1e-3), 1.0)
cv2.imwrite(sys.argv[3], np.clip(im*r[..., None], 0, 255).astype(np.uint8))
print('HEMFIX2 hem verts', len(hem), 'sleeve verts', len(slv), 'band texels', int((wt > 0).sum()), 'median lum', round(float(med), 1))
