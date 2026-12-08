# textured z-buffer CPU preview: tprev.py OUT.jpg BODY.npz [G.npz:tex.png ...]  (body flat skin colour). Sheet: drawing | preview per view.
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cam
from jbglb import gl
def render(parts, view, ss=2):
    """parts: [(Vb, F, UV or None, tex or bgr)] Blender frame -> drawing-size image"""
    P = [(gl(V), F) for V, F, _, _ in parts]; pid, tid, Z = cam.zbuffer(P, view, ss=ss)
    r, u, b = cam.basis(cam.YAW[view]); L = 0.45 * b + 0.65 * u + 0.25 * r; L /= np.linalg.norm(L)
    im = np.full(pid.shape + (3,), 215.0)
    for i, (V, F, UV, tex) in enumerate(parts):
        m = pid == i
        if not m.any(): continue
        Pg = P[i][0]; T = Pg[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        t = tid[m]; lam = (np.abs(n[t] @ L) * 0.55 + 0.45)
        if UV is None: col = np.broadcast_to(np.array(tex, float), (m.sum(), 3))
        else:
            p, _ = cam.project(Pg, view); q = p * ss - 0.5; tq = q[F[t]]; yy, xx = np.nonzero(m)
            a, bb, c = tq[:, 0], tq[:, 1], tq[:, 2]
            den = (bb[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - bb[:, 0]) * (a[:, 1] - c[:, 1]); den = np.where(np.abs(den) < 1e-12, 1e-12, den)
            w0 = ((bb[:, 1] - c[:, 1]) * (xx - c[:, 0]) + (c[:, 0] - bb[:, 0]) * (yy - c[:, 1])) / den
            w1 = ((c[:, 1] - a[:, 1]) * (xx - c[:, 0]) + (a[:, 0] - c[:, 0]) * (yy - c[:, 1])) / den; w2 = 1 - w0 - w1
            uv = w0[:, None] * UV[t, 0] + w1[:, None] * UV[t, 1] + w2[:, None] * UV[t, 2]
            H, W = tex.shape[:2]; tx = np.clip((uv[:, 0] * W).astype(int), 0, W - 1); ty = np.clip(((1 - uv[:, 1]) * H).astype(int), 0, H - 1)
            col = tex[ty, tx].astype(float); lam = lam * 0.5 + 0.5                        # baked drawing already carries shading
        im[m] = col * lam[:, None]
    D = cam.drawing(); return cv2.resize(np.clip(im, 0, 255).astype(np.uint8), (D.shape[1], D.shape[0]), interpolation=cv2.INTER_AREA)
if __name__ == '__main__':
    OUT = sys.argv[1]; B = np.load(sys.argv[2]); parts = [(B['V'], B['F'], None, (150, 175, 215))]
    for a in sys.argv[3:]:
        p, t = a.split(':'); G = np.load(p); parts.append((G['V'], G['F'], G['UV'], cv2.imread(t)))
    D = cam.drawing(); out = []
    for v in ('front', 'q34', 'profile', 'back'):
        x0, x1 = cam.PANEL[v]; out += [D[:, x0:x1], render(parts, v)[:, x0:x1]]
    cv2.imwrite(OUT, np.hstack(out)[150:], [cv2.IMWRITE_JPEG_QUALITY, 85]); print('TPREV', OUT)
