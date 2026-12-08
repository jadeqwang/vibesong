"""Tee hem band flatten (xcc21+): the drawing-painted texels end in a zigzag at the bottom hem (the tee UVs zigzag after subdiv),
so painted-vs-flattened texels read as 'teeth' above the hem. Texels whose 3D point lies within BAND m above the bottom hem
(per angle around the torso) get median luminance x synthetic fine grain (the image's own high-pass would keep the zigzag line), feathered over FEA m.
usage: hemband.py IN.png GARMENTS.npz OUT.png [BAND=0.025] [FEA=0.01]"""
import sys, numpy as np, cv2
src, ga, dst = sys.argv[1:4]; BAND = float(sys.argv[4]) if len(sys.argv) > 4 else 0.025; FEA = float(sys.argv[5]) if len(sys.argv) > 5 else 0.01
Z = np.load(ga); V = Z['suit04_tee/V']; F = Z['suit04_tee/F']; FT = Z['suit04_tee/FT']; VT = Z['suit04_tee/VT']
im = cv2.imread(src).astype(np.float32); H, W = im.shape[:2]
E = np.sort(np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]], 1); u_, c_ = np.unique(E, axis=0, return_counts=True)
bnd = np.unique(u_[c_ == 1]); hem = bnd[V[bnd, 1] < 0.95]
cz = np.median(V[hem, 2]); th = lambda X: np.arctan2(X[:, 0], X[:, 2]-cz)
ah = th(V[hem]); o = np.argsort(ah); ah, yh = ah[o], V[hem, 1][o]
def yhem(a): return np.interp(a, np.r_[ah-2*np.pi, ah, ah+2*np.pi], np.r_[yh, yh, yh])
hv = V[:, 1] - yhem(th(V))                                  # height above the local hem, per vertex
hmap = np.full((H, W), np.inf, np.float32)
for f, ft in zip(F, FT):
    if hv[f].min() > BAND+FEA+0.01: continue
    Q = np.c_[VT[ft, 0]*W, (1-VT[ft, 1])*H]; x0, y0 = np.floor(Q.min(0)).astype(int); x1, y1 = np.ceil(Q.max(0)).astype(int)
    x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W-1), min(y1, H-1)
    if x1 < x0 or y1 < y0: continue
    xs, ys = np.meshgrid(np.arange(x0, x1+1)+.5, np.arange(y0, y1+1)+.5)
    T = np.array([[Q[0, 0]-Q[2, 0], Q[1, 0]-Q[2, 0]], [Q[0, 1]-Q[2, 1], Q[1, 1]-Q[2, 1]]])
    if abs(np.linalg.det(T)) < 1e-14: continue
    l_ = np.einsum('ij,jhw->ihw', np.linalg.inv(T), np.stack([xs-Q[2, 0], ys-Q[2, 1]]))
    b = np.stack([l_[0], l_[1], 1-l_[0]-l_[1]], -1); m = (b >= -0.02).all(-1)
    py, px = np.nonzero(m); h = np.einsum('nk,k->n', b[py, px], hv[f]); cur = hmap[py+y0, px+x0]
    hmap[py+y0, px+x0] = np.minimum(cur, h)
lum = im.mean(2); isl = lum > 4; med = np.median(lum[isl])
w = np.clip((BAND+FEA-hmap)/FEA, 0, 1)*isl
hp0 = np.clip(lum/np.maximum(cv2.GaussianBlur(lum, (0, 0), 2), 1e-3), 0.9, 1.1)
# synthetic grain (the image's own high-pass kept the 1-2 px painted-edge zigzag line); std matched to the painted tee
sd = float(hp0[isl & (w == 0)].std()); hp = 1 + cv2.GaussianBlur(np.random.default_rng(3).normal(0, 1, lum.shape).astype(np.float32), (0, 0), 0.7)*sd*1.6
r = np.where(isl, (1-w)+w*(med*hp)/np.maximum(lum, 1e-3), 1.0)
cv2.imwrite(dst, np.clip(im*r[..., None], 0, 255).astype(np.uint8))
print('HEMBAND texels flattened', int((w > 0.5).sum()), 'band', BAND, 'median', round(float(med), 1), '->', dst)
