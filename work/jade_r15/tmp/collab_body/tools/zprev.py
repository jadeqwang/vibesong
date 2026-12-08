# z-buffered CPU preview (true occlusion) of body + garments: zprev.py OUT.jpg BODY.npz [G.npz:b,g,r ...]; prints skin-visible px per view
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cam
from jbglb import gl
OUT = sys.argv[1]; B = np.load(sys.argv[2]); parts = [(gl(B['V']), B['F'])]; cols = [(150, 175, 215)]
for a in sys.argv[3:]:
    p, c = a.split(':'); G = np.load(p); parts.append((gl(G['V']), G['F'])); cols.append(tuple(int(x) for x in c.split(',')))
D = cam.drawing(); out = []; ss = 2
for v in ('front', 'q34', 'profile', 'back'):
    pid, tid, z = cam.zbuffer(parts, v, ss=ss)
    r, u, b = cam.basis(cam.YAW[v]); L = 0.5 * b + 0.6 * u + 0.3 * r; L /= np.linalg.norm(L)
    im = np.full(pid.shape + (3,), 215, np.uint8)
    for i, (Pg, F) in enumerate(parts):
        T = Pg[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        lam = np.abs(n @ L) * 0.75 + 0.25; m = pid == i; im[m] = (np.array(cols[i])[None] * lam[tid[m]][:, None]).astype(np.uint8)
    im = cv2.resize(im, (D.shape[1], D.shape[0]), interpolation=cv2.INTER_AREA); x0, x1 = cam.PANEL[v]
    print(v, 'body px', int((pid == 0).sum()))
    out += [D[:, x0:x1], im[:, x0:x1]]
cv2.imwrite(OUT, np.hstack(out)[200:], [cv2.IMWRITE_JPEG_QUALITY, 85]); print('ZPREV', OUT)
