# eyelib20.py : r20 (Jade) shared eye helpers. iris_circles(etex) -> [(cx, cy, R) per texture half] of the fitted iris in build/TAG_etex.png (1024x512):
# Hough circles near the expected place (Jade literals, measured on the g6 fit: left half (243,268) R 62, right half (768-512,265) R 65; re-derive per character).
# pupil_bary(S, circles, W, H) -> per eye index (0 = x>0) (triangle id, barycentric) of the iris centre on the eye mesh, for projecting the pupil point.
import cv2, numpy as np
EXPECT = [(243.0, 268.0, 62.0), (256.0, 265.0, 65.0)]
def iris_circles(src):
    H, Wd = src.shape[:2]; out = []
    for h in (0, 1):
        half = src[:, h * Wd // 2:(h + 1) * Wd // 2]; g = cv2.GaussianBlur(cv2.cvtColor(half, cv2.COLOR_BGR2GRAY), (0, 0), 2); ex = EXPECT[h]
        cs = cv2.HoughCircles(g, cv2.HOUGH_GRADIENT, dp=1, minDist=20, param1=60, param2=18, minRadius=50, maxRadius=78); c = ex
        if cs is not None:
            k = cs[0][np.argmin([abs(q[0] - ex[0]) + abs(q[1] - ex[1]) + abs(q[2] - ex[2]) for q in cs[0]])]
            if abs(k[0] - ex[0]) < 15 and abs(k[1] - ex[1]) < 15 and abs(k[2] - ex[2]) < 10: c = tuple(float(x) for x in k)
        out.append(c)
    return out
def pupil_bary(S, circles, Wd, H):
    euv = S.euv.cpu().numpy().reshape(-1, 3, 2); etr = S.etri.cpu().numpy(); side = S.eye_side.cpu().numpy() > 0.5; res = [None, None]
    for h, (cx, cy, R) in enumerate(circles):
        p = np.array([(h * Wd / 2 + cx + 0.5) / Wd, 1 - (cy + 0.5) / H]); a, b, c = euv[:, 0], euv[:, 1], euv[:, 2]; v0 = b - a; v1 = c - a; v2 = p[None] - a
        den = v0[:, 0] * v1[:, 1] - v1[:, 0] * v0[:, 1]; den = np.where(np.abs(den) < 1e-12, 1e-12, den); u = (v2[:, 0] * v1[:, 1] - v1[:, 0] * v2[:, 1]) / den; w = (v0[:, 0] * v2[:, 1] - v2[:, 0] * v0[:, 1]) / den
        ok = (u >= -1e-4) & (w >= -1e-4) & (u + w <= 1 + 1e-4); t = int(np.nonzero(ok)[0][0]); res[0 if side[etr[t, 0]] else 1] = (t, np.array([1 - u[t] - w[t], u[t], w[t]]))
    return res

def pupil_front(S, st, W15):
    """per eye (0 = x>0): (triangle, bary, uv) of the eye-surface point that projects onto the DRAWN iris centre (mediapipe 473 / 468) in the front view at the fitted front gaze.
    The front view is what the photometric fit got right, so this is the true pupil point of the fitted texture."""
    import torch, sys; from fitlib import T, cam_basis, project
    v = 'head_front'; lm = np.load(f'{W15}/metric/ref/{v}_mp.npy'); p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
    Ve = S.eyes(T(st['ec']), T(st['es']), T(st['gaze_' + v])); etr = S.etri.long(); euv = S.euv.cpu().numpy().reshape(-1, 3, 2); side = S.eye_side.cpu().numpy() > 0.5
    bs = np.array([(a, b_, 1 - a - b_) for a in np.linspace(0, 1, 13) for b_ in np.linspace(0, 1, 13) if a + b_ <= 1 + 1e-9], np.float32)
    P = torch.einsum('kj,tjd->tkd', T(bs), Ve[etr]); nT, nK = P.shape[:2]; _, px, _ = project(P.reshape(-1, 3), cam, 1024); px = px.cpu().numpy()[:, :2].reshape(nT, nK, 2)
    zc = ((P - tgt) @ B.T)[..., 2].cpu().numpy(); res = [None, None]
    import cv2 as _cv; DI = drawn_iris(_cv.imread(f'/home/jade/Documents/vibesong/assets/concepts/jade_turn_r2/{v}.png'), lm); ppm = 1024 / float(cam['size'])
    for e, li in ((0, 1), (1, 0)):
        m = (side[etr[:, 0].cpu().numpy()] == (e == 0)); d = np.linalg.norm(px - np.array(DI[li][:2]), axis=2); d = np.where(m[:, None], d, 1e9); d = np.where(d < 1.5, d - 1e3 * 0 , d)
        cand = np.argwhere(d < max(1.0, d.min() + 0.3)); k = cand[np.argmax(zc[cand[:, 0], cand[:, 1]])]   # nearest the camera among the hits (front of the eyeball, not its back)
        uvc = (bs[k[1]][:, None] * euv[k[0]]).sum(0); uva = np.einsum('kj,tjd->tkd', bs, euv); ring = (np.abs(d - DI[li][2]) < 0.6) & (zc > zc[k[0], k[1]] - 0.012) & m[:, None]   # surface samples that project onto the drawn limbus circle
        Rt = float(np.median(np.linalg.norm((uva[ring] - uvc) * np.array([1024.0, 512.0]), axis=1)))   # iris radius in texture px (1024x512 eye texture)
        res[e] = (int(k[0]), bs[k[1]], (bs[k[1]][:, None] * euv[k[0]]).sum(0), float(d[k[0], k[1]]), Rt, DI[li])
    return res
def drawn_iris(raw, lm):
    """iris (limbus) circle per image eye [image-left (mp 468), image-right (473)] in a drawing: (cx, cy, r) px. Mediapipe's iris is 2-4 px off and ~18 % too small on these
    stylised 3/4 eyes, so search around it for the circle with the strongest dark-inside / white-outside step along the arcs that border sclera."""
    L = cv2.GaussianBlur(raw.astype(np.float32) @ np.array([0.114, 0.587, 0.299], np.float32), (0, 0), 1.0); out = []
    th = np.linspace(0, 2 * np.pi, 180, endpoint=False); ct, sn = np.cos(th), np.sin(th)
    def smp(X, Y): return cv2.remap(L, X.astype(np.float32)[None], Y.astype(np.float32)[None], cv2.INTER_LINEAR)[0]
    for ci in (468, 473):
        c0 = lm[ci, :2]; r0 = float(np.linalg.norm(lm[ci + 1:ci + 5, :2] - c0, axis=1).mean()) * 1.18; best = (-1, None)
        for r in np.arange(r0 - 4, r0 + 4.01, 0.5):
            for dx in np.arange(-7, 7.01, 0.5):
                for dy in np.arange(-5, 5.01, 0.5):
                    cx, cy = c0[0] + dx, c0[1] + dy; lo = smp(cx + (r + 2.5) * ct, cy + (r + 2.5) * sn); li = smp(cx + (r - 2.5) * ct, cy + (r - 2.5) * sn)
                    s = float((np.clip(lo - li, 0, 90) * (lo > 150)).sum())
                    if s > best[0]: best = (s, (cx, cy, r))
        out.append(best[1])
    return out

def tex_iris_radius(et, cx, cy):
    """limbus radius (px) of the fitted iris in one half of the eye texture: the strongest dark->bright step of the lower-arc median luminance about (cx, cy)"""
    L = et.astype(np.float32) @ np.array([0.114, 0.587, 0.299], np.float32); a = np.linspace(np.pi * 0.15, np.pi * 0.85, 60); rs = np.arange(40, 100, 1.0)
    pr = np.array([np.median(L[np.clip((cy + r * np.sin(a)).astype(int), 0, L.shape[0] - 1), np.clip((cx + r * np.cos(a)).astype(int), 0, L.shape[1] - 1)]) for r in rs]); st_ = pr[4:] - pr[:-4]; return float(rs[int(st_.argmax())] + 2.0)
