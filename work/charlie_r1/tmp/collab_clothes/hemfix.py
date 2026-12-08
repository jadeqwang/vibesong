"""Tee texture: even out the hem band (texels within BAND m above the bottom hem, rest pose), where the drawing shows jeans so
projtex had to inpaint (jagged light/dark teeth). Luminance clamped to the tee median +-6 %, hue/grain kept (xcc).
usage: hemfix.py GARMENTS.npz IN.png OUT.png [band=0.03]"""
import sys, numpy as np, cv2
G = np.load(sys.argv[1]); im = cv2.imread(sys.argv[2]).astype(np.float32); BAND = float(sys.argv[4]) if len(sys.argv) > 4 else 0.03
V = G['suit04_tee/V']; F = G['suit04_tee/F']; VT = G['suit04_tee/VT']; FT = G['suit04_tee/FT']; H, W = im.shape[:2]
E = np.sort(np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]], 1); u, c = np.unique(E, axis=0, return_counts=True); bv = np.unique(u[c == 1])
hem = bv[V[bv, 1] < 1.0]; hy = V[hem, 1].max()
yv = np.full((H, W), 9.0, np.float32)
for f, ft in zip(F, FT):
    if V[f, 1].min() > hy+BAND+0.01: continue
    q = np.c_[VT[ft, 0]*W, (1-VT[ft, 1])*H].astype(np.int32); m = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(m, q, 1)
    yv[m > 0] = np.minimum(yv[m > 0], V[f, 1].mean())
band = yv < hy+BAND; lum = im.mean(2); isl = lum > 4; med = np.median(lum[isl & ~band])
w = cv2.GaussianBlur(band.astype(np.float32), (0, 0), 3)
cl = np.clip(lum, med*0.94, med*1.06); r = np.where(isl, (1-w)+w*cl/np.maximum(lum, 1e-3), 1.0)
cv2.imwrite(sys.argv[3], np.clip(im*r[..., None], 0, 255).astype(np.uint8)); print('HEMFIX band texels', int(band.sum()), 'hem y', round(float(hy), 3))
