"""v4.8 (unit v48_patch06, Jade 10-22): card 06's 1420 MHz patch "floats" in v4.7 (pb_patchtrack47: a rigid upright disc, template-matched,
bigger than the drawn label, never rotating or foreshortening with the arm). This one behaves as if sewn on:
  - pose from the sleeve itself, every frame: the drawn label's ring is fitted (inner ellipse = position + foreshortened axes, as pb_trio47_patch),
    and the in-plane rotation psi is found by matching the clean asset's text layout to the drawn label's dark strokes (search -70..70 deg);
  - only sub-pixel noise is smoothed (centred median 3 + Gaussian 0.7 frames: no lag);
  - the asset is warped by sqrt(Q) R(psi) onto the label (ring on ring, so it covers the old label exactly, no bigger);
  - the sleeve's shading passes over it: low-frequency luma of the label region with the label inpainted away, relative to the jacket white;
  - soft ~1 px pencil edge; the frame's own paper grain;
  - occluders (her hand, the rainbow pencil) are masked out by colour instead of fading the patch.
    $OSPY tools/cutscenes/pb_sewn48.py IN.mp4 OUT.mp4 --seed=X,Y [--scale=1.25] [--debug=DIR]
IN at any fps (output keeps it)."""
import sys, os, json, subprocess, cv2, numpy as np
from scipy.ndimage import median_filter, binary_fill_holes
FF = "/home/jade/Documents/vibesong/.venv/lib/python3.12/site-packages/imageio_ffmpeg/binaries/ffmpeg-linux-x86_64-v7.0.2"
R = "/home/jade/Documents/vibesong/"
a = [x for x in sys.argv[1:] if not x.startswith('--')]; o = dict((x[2:].split('=', 1) + [''])[:2] for x in sys.argv[1:] if x.startswith('--'))
src, out = a[0], a[1]; SC = float(o.get('scale', 1.25)); dbg = o.get('debug')
if dbg: os.makedirs(dbg, exist_ok=True)
cap = cv2.VideoCapture(src); fps = cap.get(cv2.CAP_PROP_FPS); F = []
while True:
    ok, f = cap.read()
    if not ok: break
    F.append(f)
N = len(F)

# ---- 1. the drawn label's ring: inner ellipse (as pb_trio47_patch.detect)
def detect(f, cx, cy, Rr=70):
    x0, y0 = int(cx) - Rr, int(cy) - Rr; roi = f[y0:y0 + 2 * Rr, x0:x0 + 2 * Rr]
    g = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY); hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
    D = cv2.morphologyEx((g < 100).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    holes = (binary_fill_holes(D) & (D == 0) & (hsv[..., 1] < 80)).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(holes, 4); pts = []
    for i in range(1, n):
        if st[i, 4] < 6 or np.hypot(cen[i, 0] - Rr, cen[i, 1] - Rr) > 48: continue
        ys, xs = np.where(lab == i); pts.append(np.stack([xs, ys], 1))
    if not pts: return None
    P = np.concatenate(pts).astype(np.float32)
    if len(P) < 150: return None
    hull = cv2.convexHull(P)
    if len(hull) < 6: return None
    (ex, ey), (w, h), ang = cv2.fitEllipse(hull)
    if not (14 < min(w, h) < 80 and 30 < max(w, h) < 110): return None
    return [ex + x0, ey + y0, w, h, ang]

def occluders(reg, foot=None):
    """what covers the patch (her hand, the rainbow pencil): inside the patch footprint the sleeve can only be label white, ink, or the orange band;
    any other colour is an occluder. Closed across the hand's own outline strokes, then grown 2 px."""
    hsv = cv2.cvtColor(reg, cv2.COLOR_BGR2HSV); H, S, V = hsv[..., 0].astype(int), hsv[..., 1].astype(int), hsv[..., 2].astype(int)
    sleeve = ((S < 45) & (V > 150)) | (V < 110) | ((H >= 4) & (H <= 22) & (S >= 110))
    m = (~sleeve).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8); keep = np.zeros_like(m)
    for i in range(1, n):
        if st[i, 4] >= 80: keep[lab == i] = 1
    keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    keep = cv2.dilate(keep, np.ones((5, 5), np.uint8))
    if foot is not None: keep = keep * (foot > 0)
    return keep

E = []; cx, cy = (float(v) for v in o.get('seed', '720,719').split(','))
for k in range(N):
    d = detect(F[k], cx, cy)
    if d:
        Bx = int(max(d[2], d[3]) * SC) + 4; x0, y0 = int(d[0]) - Bx, int(d[1]) - Bx; disc = np.zeros((2 * Bx, 2 * Bx), np.uint8)
        cv2.ellipse(disc, ((d[0] - x0, d[1] - y0), (d[2] * SC, d[3] * SC), d[4]), 1, -1)
        if occluders(F[k][y0:y0 + 2 * Bx, x0:x0 + 2 * Bx], disc).sum() > 0.06 * disc.sum(): d = None   # a hand over the label spoils the ring fit
    E.append(d if d else [np.nan] * 5)
    if d: cx, cy = d[0], d[1]
E = np.array(E, np.float64); okm = ~np.isnan(E[:, 0]); print("ring detected", int(okm.sum()), "of", N)
def toQ(w, h, an):
    t = np.deg2rad(an); Rm = np.float64([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]]); return Rm @ np.diag([(w / 2) ** 2, (h / 2) ** 2]) @ Rm.T
X = np.full((N, 5), np.nan)
for k, r in enumerate(E):
    if not np.isnan(r[0]): Q = toQ(r[2], r[3], r[4]); X[k] = [r[0], r[1], Q[0, 0], Q[0, 1], Q[1, 1]]
idx = np.arange(N)
for j in range(5): X[:, j] = np.interp(idx, idx[okm], X[okm, j])
def sm(v, med=3, sig=0.7):
    v = median_filter(v, size=med, mode='nearest'); return cv2.GaussianBlur(v.reshape(-1, 1), (1, 0), sig).ravel() if sig > 0 else v
X = np.stack([sm(X[:, j]) for j in range(5)], 1)
def sqrtQ(k):
    Q = np.float64([[X[k, 2], X[k, 3]], [X[k, 3], X[k, 4]]]); ev, V = np.linalg.eigh(Q); ev = np.maximum(ev, 1); return V @ np.diag(np.sqrt(ev)) @ V.T

# ---- 2. the asset
pp = cv2.imread(R + "inputs/sleeve_patch_1420MHz.png", cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
PS = 400; SS = 4; pp = cv2.resize(pp, (PS, PS), interpolation=cv2.INTER_AREA); lum = pp[..., :3].mean(2); pal = pp[..., 3]
yy, xx = np.mgrid[:PS, :PS]; rr = np.hypot(xx - PS / 2, yy - PS / 2) / (PS / 2)
txt = ((lum < 0.45) & (rr < 0.74)).astype(np.float32)                  # the text strokes inside the ring
def Mf_for(Mq, psi, scale, cx, cy, bx0, by0, ss):
    c, s = np.cos(np.deg2rad(psi)), np.sin(np.deg2rad(psi)); Rp = np.float64([[c, -s], [s, c]])
    M = Mq @ Rp * scale / (PS / 2) * ss; T = np.float64([cx - bx0, cy - by0]) * ss - M @ np.float64([PS / 2, PS / 2]); return np.hstack([M, T[:, None]])

# ---- 3. in-plane rotation: best match of the asset's text layout to the drawn label's dark strokes (inside the inner ring)
PSI = np.full(N, np.nan); PSC = np.zeros(N)
for k in range(N):
    if not okm[k]: continue
    cx, cy = X[k, 0], X[k, 1]; Mq = sqrtQ(k); Bx = int(np.abs(Mq).sum(1).max() * SC) + 4; bx0, by0 = int(cx) - Bx, int(cy) - Bx; BB = 2 * Bx
    reg = F[k][by0:by0 + BB, bx0:bx0 + BB]; g = cv2.cvtColor(reg, cv2.COLOR_BGR2GRAY).astype(np.float32)
    inner = cv2.warpAffine((rr < 0.74).astype(np.float32), Mf_for(Mq, 0, SC, cx, cy, bx0, by0, 1), (BB, BB)) > 0.5
    dk = np.clip((140 - g) / 100, 0, 1) * inner; dk = cv2.GaussianBlur(dk, (0, 0), 1.2)
    best = (-1, 0)
    for psi in range(-70, 71, 2):
        t = cv2.warpAffine(txt, Mf_for(Mq, psi, SC, cx, cy, bx0, by0, 1), (BB, BB)); t = cv2.GaussianBlur(t, (0, 0), 1.2)
        a_, b_ = t[inner].ravel(), dk[inner].ravel()
        if a_.std() < 1e-6 or b_.std() < 1e-6: continue
        r = np.corrcoef(a_, b_)[0, 1]
        if r > best[0]: best = (r, psi)
    for psi in np.arange(best[1] - 2, best[1] + 2.01, 0.5):                # refine
        t = cv2.GaussianBlur(cv2.warpAffine(txt, Mf_for(Mq, psi, SC, cx, cy, bx0, by0, 1), (BB, BB)), (0, 0), 1.2)
        r = np.corrcoef(t[inner].ravel(), dk[inner].ravel())[0, 1]
        if r > best[0]: best = (r, psi)
    PSI[k], PSC[k] = best[1], best[0]
pok = ~np.isnan(PSI) & (PSC > 0.25); print("rotation matched", int(pok.sum()), "of", N, "median r", round(float(np.median(PSC[pok])), 2))
PSI = np.interp(idx, idx[pok], PSI[pok]); PSI = sm(PSI, med=5, sig=1.0)
if dbg: json.dump({'ellipse_raw': np.where(np.isnan(E), None, E).tolist(), 'X': X.tolist(), 'psi': PSI.tolist(), 'psi_r': PSC.tolist()}, open(dbg + '/track.json', 'w'))

# ---- 3b. (--mode=ecc, default) pose from the sleeve itself: ECC affine registration of the drawn label (+ its ring) to frame 0, every frame,
# occluders masked; frame 0's ring fit + text rotation give the patch's rest pose, the affine carries it (position, rotation, scale, shear =
# foreshortening as the arm turns). Robust where the ring fit fails (strokes touching the ring) and through partial occlusion.
if o.get('mode', 'ecc') == 'ecc':
    # keyframe-chained ECC: register frame k to the last good keyframe (the drawn label gets redrawn as the take goes on, so a fixed frame-0
    # template stops matching); P_k = full affine frame-k0 -> frame-k coords. A new keyframe when the match to the current one weakens.
    k0 = int(np.argmax(okm)); c0 = X[k0, :2].copy(); Mq0 = sqrtQ(k0); psi0 = PSI[k0]
    Rr = int(np.abs(Mq0).sum(1).max() * SC * 1.15) + 2; Wn = Rr + 36
    crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-5)
    H3 = lambda W: np.vstack([W, [0, 0, 1]])
    P = [None] * N; P[k0] = np.eye(3); CC = np.zeros(N); CC[k0] = 1; key = k0; KEYS = [k0]
    c0_, s0_ = np.cos(np.deg2rad(psi0)), np.sin(np.deg2rad(psi0)); G0 = Mq0 @ np.float64([[c0_, -s0_], [s0_, c0_]])
    def ell_pose(k):   # frame k's ring fit + text rotation, as an affine from frame k0 (patch geometry G0 at c0 -> Gk at ck)
        c_, s_ = np.cos(np.deg2rad(PSI[k])), np.sin(np.deg2rad(PSI[k])); Gk = sqrtQ(k) @ np.float64([[c_, -s_], [s_, c_]])
        L = Gk @ np.linalg.inv(G0); t = X[k, :2] - L @ c0; return np.vstack([np.hstack([L, t[:, None]]), [0, 0, 1]])
    def window(k, c): x0, y0 = int(c[0]) - Wn, int(c[1]) - Wn; return x0, y0
    for k in range(k0 + 1, N):
        ck = (P[key] @ np.r_[c0, 1])[:2]; x0, y0 = window(key, ck)
        T = cv2.cvtColor(F[key], cv2.COLOR_BGR2GRAY).astype(np.float32)[y0:y0 + 2 * Wn, x0:x0 + 2 * Wn]
        I = cv2.cvtColor(F[k], cv2.COLOR_BGR2GRAY).astype(np.float32)[y0:y0 + 2 * Wn, x0:x0 + 2 * Wn]
        disc = np.zeros(T.shape, np.uint8); Lk = P[key][:2, :2]
        cv2.ellipse(disc, ((ck[0] - x0, ck[1] - y0), (2 * Rr * np.linalg.norm(Lk[:, 0]), 2 * Rr * np.linalg.norm(Lk[:, 1])), 0), 1, -1)
        m = disc * (1 - occluders(F[key][y0:y0 + 2 * Wn, x0:x0 + 2 * Wn])) * (1 - occluders(F[k][y0:y0 + 2 * Wn, x0:x0 + 2 * Wn]))
        if m.sum() < 0.4 * disc.sum():
            if okm[k] and PSC[k] > 0.3: P[k] = ell_pose(k); CC[k] = -1; key = k; KEYS.append(k)
            continue
        # init: the motion since the keyframe so far (last solved frame relative to key), else identity
        last = max(j for j in range(k) if P[j] is not None)
        Tw = np.float64([[1, 0, x0], [0, 1, y0], [0, 0, 1]]); init = (np.linalg.inv(Tw) @ P[last] @ np.linalg.inv(P[key]) @ Tw)[:2].astype(np.float32)
        try:
            cc, Wk = cv2.findTransformECC(cv2.GaussianBlur(T, (0, 0), 1.5), cv2.GaussianBlur(I, (0, 0), 1.5), init, cv2.MOTION_AFFINE, crit, m.astype(np.uint8), 5)
        except cv2.error:
            if okm[k] and PSC[k] > 0.3: P[k] = ell_pose(k); CC[k] = -1; key = k; KEYS.append(k)
            continue
        if cc < 0.85 and okm[k] and PSC[k] > 0.3:          # the label got redrawn (e.g. after the hand passes): re-anchor on its own ring
            P[k] = ell_pose(k); CC[k] = -1; key = k; KEYS.append(k); continue
        if cc < 0.6: continue
        P[k] = Tw @ H3(Wk) @ np.linalg.inv(Tw) @ P[key]; CC[k] = cc
        if cc < 0.95 and occluders(F[k][y0:y0 + 2 * Wn, x0:x0 + 2 * Wn])[disc > 0].mean() < 0.10: key = k; KEYS.append(k)
    aok = np.array([q is not None for q in P]); print("ECC registered", int(aok.sum()), "of", N, "median cc", round(float(np.median(CC[aok])), 3), "keys", KEYS)
    A = np.full((N, 6), np.nan)
    for k in range(N):
        if P[k] is not None: A[k] = P[k][:2].ravel()
    for j in range(6): A[:, j] = np.interp(idx, idx[aok], A[aok, j])
    A = np.stack([sm(A[:, j]) for j in range(6)], 1)
    c, s_ = np.cos(np.deg2rad(psi0)), np.sin(np.deg2rad(psi0)); Rp0 = np.float64([[c, -s_], [s_, c]])
    POSE = []
    for k in range(N):
        Wk = A[k].reshape(2, 3); POSE.append((Wk[:, :2] @ c0 + Wk[:, 2], Wk[:, :2] @ Mq0 @ Rp0))
    if dbg: json.dump({'P': A.tolist(), 'cc': CC.tolist(), 'k0': k0, 'psi0': psi0, 'keys': KEYS}, open(dbg + '/ecc.json', 'w'))
else:
    POSE = []
    for k in range(N):
        c, s_ = np.cos(np.deg2rad(PSI[k])), np.sin(np.deg2rad(PSI[k])); POSE.append((X[k, :2], sqrtQ(k) @ np.float64([[c, -s_], [s_, c]])))

# ---- 4. composite
tmpd = R + "engine/out/dev/tmp/v48_sewn/"; os.makedirs(tmpd, exist_ok=True)
for k in range(N):
    f = F[k].copy(); (cx, cy), Mq = POSE[k]
    Bx = int(np.abs(Mq).sum(1).max() * SC) + 12; bx0, by0 = int(cx) - Bx, int(cy) - Bx; BB = 2 * Bx
    Mf = Mf_for(Mq, 0, SC, cx, cy, bx0, by0, SS)
    L = cv2.resize(cv2.warpAffine(lum, Mf, (BB * SS, BB * SS), flags=cv2.INTER_LINEAR, borderValue=0), (BB, BB), interpolation=cv2.INTER_AREA)
    A = cv2.resize(cv2.warpAffine(pal, Mf, (BB * SS, BB * SS), flags=cv2.INTER_LINEAR, borderValue=0), (BB, BB), interpolation=cv2.INTER_AREA)
    reg = f[by0:by0 + BB, bx0:bx0 + BB].astype(np.float32); reg8 = reg.astype(np.uint8)
    hsv = cv2.cvtColor(reg8, cv2.COLOR_BGR2HSV); gr = cv2.cvtColor(reg8, cv2.COLOR_BGR2GRAY).astype(np.float32)
    wsel = (hsv[..., 1] < 45) & (hsv[..., 2] > 170) & (A < 0.05)
    white = np.median(reg[wsel], axis=0) if wsel.sum() > 30 else np.float32([228, 232, 240])
    dark = np.float32([42, 38, 48])
    # sleeve shading: inpaint the drawn label away, then its low-frequency luma relative to the jacket white
    # sleeve shading: the drawn label's own light parts (its white, not the ink) low-passed, relative to their median -> only the gradient
    # of light across the patch (folds, the shadow side of the arm) is kept; mean 1, gentle
    foot = A > 0.5; lite = foot & (gr > 150)
    if lite.sum() > 60:
        wgt = cv2.GaussianBlur(lite.astype(np.float32), (0, 0), 6.0) + 1e-3
        lowv = cv2.GaussianBlur(np.where(lite, gr, 0).astype(np.float32), (0, 0), 6.0) / wgt
        shade = np.clip(lowv / np.median(gr[lite]), 0.88, 1.04)[..., None]
    else: shade = np.ones(gr.shape + (1,), np.float32)
    tt = np.clip((L - 0.18) / (0.88 - 0.18), 0, 1)[..., None]
    col = (dark * (1 - tt) + white * tt) * (1 - (1 - shade) * (0.35 + 0.65 * tt))   # shadows darken the white more than the ink
    grain = np.clip(gr / (cv2.GaussianBlur(gr, (0, 0), 2.5) + 1), 0.85, 1.12)[..., None]
    col = cv2.GaussianBlur(col * (1 + (grain - 1) * 0.6), (0, 0), 0.45)
    al = cv2.GaussianBlur(A, (0, 0), 0.9)                                # soft ~1 px pencil edge
    occ = cv2.GaussianBlur(occluders(reg8).astype(np.float32), (0, 0), 0.8)   # whole region (a footprint-limited mask left a faint rim on the hand)
    al = (al * (1 - occ))[..., None]
    f[by0:by0 + BB, bx0:bx0 + BB] = np.clip(reg * (1 - al) + col * al, 0, 255).astype(np.uint8)
    if dbg and k % 4 == 0:
        x0, y0 = int(cx) - 110, int(cy) - 110; cv2.imwrite(f"{dbg}/ab_{k:03d}.jpg", np.hstack([F[k][y0:y0 + 220, x0:x0 + 220], f[y0:y0 + 220, x0:x0 + 220]]))
    cv2.imwrite(f"{tmpd}f_{k:05d}.png", f)
subprocess.run([FF, "-v", "error", "-y", "-framerate", f"{fps:g}", "-i", tmpd + "f_%05d.png", "-c:v", "libx264", "-crf", "10", "-preset", "slow",
                "-pix_fmt", "yuv420p", "-r", f"{fps:g}", out], check=True)
for x in os.listdir(tmpd): os.remove(tmpd + x)
os.rmdir(tmpd); print("wrote", out, N, "frames")
