"""v4.8 (unit v48_patch06 round 2, Jade 10-22: "it floats over hair and when the arm moves, part of the disc should become invisible and face away
from the camera"): the 1420 MHz patch as a DECAL on a cylinder (the upper arm), with a hair/outline matte.
  - per frame, the label's pose comes from pb_sewn48's tracks (TRACK_DIR/track_ecc.json + track_rot.json: label centre, its affine, text rotation);
  - the arm: the outer silhouette line next to the label (thin dark outline strokes, RANSAC, on the outer side = right/up, away from body and hair)
    gives the axis direction a and the limb; the arm radius R = RFAC x the patch's true radius (anatomy: patch ~8 cm on a ~35 cm sleeve);
    the label's angle round the arm: sin(theta_c) = (R - d_out) / R;
  - rendering: each screen pixel near the label -> (across x, along t) relative to the axis -> theta = asin(x / R) (front surface only) ->
    arc s = R (theta - theta_c) -> asset coords: the part that would wrap past the limb is never seen, the part near it compresses;
    a mild limb darkening (0.92 + 0.08 cos theta) on top of the sleeve's own shading (as pb_sewn48);
  - the drawn (garbled) label is erased first (each pixel takes the colour just outside the label on its own ray; outline/hair strokes kept), so the compressed decal never uncovers it;
  - matte: dark strokes connected to the dark mass OUTSIDE the drawn label (her hair, the arm's outline) stay on top, plus the strands' continuation
    across the drawn ring; her hand and the pencil by colour (as pb_sewn48). Pose smoothed with a centred median 5 + Gaussian 1 (no lag).
    $OSPY tools/cutscenes/pb_cyl48.py IN.mp4 TRACK_DIR OUT.mp4 [--rfac=1.35] [--debug=DIR]"""
import sys, os, json, subprocess, cv2, numpy as np
from scipy.ndimage import median_filter
FF = "/home/jade/Documents/vibesong/.venv/lib/python3.12/site-packages/imageio_ffmpeg/binaries/ffmpeg-linux-x86_64-v7.0.2"
R0 = "/home/jade/Documents/vibesong/"
a_ = [x for x in sys.argv[1:] if not x.startswith('--')]; o = dict((x[2:].split('=', 1) + [''])[:2] for x in sys.argv[1:] if x.startswith('--'))
src, tdir, out = a_[0], a_[1].rstrip('/') + '/', a_[2]; RFAC = float(o.get('rfac', 1.35)); dbg = o.get('debug')
if dbg: os.makedirs(dbg, exist_ok=True)
cap = cv2.VideoCapture(src); fps = cap.get(cv2.CAP_PROP_FPS); F = []
while True:
    ok, f = cap.read()
    if not ok: break
    F.append(f)
N = len(F); idx = np.arange(N)
E = json.load(open(tdir + "track_ecc.json")); RT = json.load(open(tdir + "track_rot.json"))
P = np.array(E["P"]); k0 = E["k0"]; psi0 = E["psi0"]; X = np.array(RT["X"])
c0 = X[k0, :2]; Q = np.float64([[X[k0, 2], X[k0, 3]], [X[k0, 3], X[k0, 4]]]); ev, V = np.linalg.eigh(Q); Mq0 = V @ np.diag(np.sqrt(ev)) @ V.T
cs, sn = np.cos(np.deg2rad(psi0)), np.sin(np.deg2rad(psi0)); G0 = Mq0 @ np.float64([[cs, -sn], [sn, cs]]) * 1.25   # asset unit disc -> px (frame k0)
def sm(v, med=5, sig=1.0):
    return cv2.GaussianBlur(median_filter(v, size=med, mode='nearest').reshape(-1, 1), (1, 0), sig).ravel()

# ---- 1. per frame: label centre + affine, and the outer silhouette line
C = np.zeros((N, 2)); GG = np.zeros((N, 2, 2)); LINE = np.full((N, 3), np.nan)   # LINE = (n angle, d_out, -)
for k in range(N):
    Wk = P[k].reshape(2, 3); C[k] = Wk[:, :2] @ c0 + Wk[:, 2]; GG[k] = Wk[:, :2] @ G0
    r = float(np.sqrt(abs(np.linalg.det(GG[k])))); g = cv2.cvtColor(F[k], cv2.COLOR_BGR2GRAY); B = 130
    x0, y0 = int(C[k, 0]) - B, int(C[k, 1]) - B; roi = g[y0:y0 + 2 * B, x0:x0 + 2 * B]
    dark = (roi < 95).astype(np.uint8); thick = cv2.dilate(cv2.morphologyEx(dark, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)), np.ones((5, 5), np.uint8))
    thin = dark & (1 - thick); yy, xx = np.mgrid[:2 * B, :2 * B]; dd = np.hypot(xx - B, yy - B)
    pa = np.stack([xx - B, yy - B], -1) @ np.linalg.inv(GG[k]).T; lab = (np.hypot(pa[..., 0], pa[..., 1]) < 1.12).astype(np.uint8)
    ys, xs = np.where((thin & (1 - lab) & (dd < 110)) > 0); pts = np.stack([xs - B, ys - B], 1).astype(np.float64)
    best = None; rng = np.random.default_rng(k)
    for it in range(800):
        if len(pts) < 40: break
        i, j = rng.choice(len(pts), 2, replace=False); p, q = pts[i], pts[j]; v = q - p; L = np.linalg.norm(v)
        if L < 15: continue
        v /= L; nrm = np.array([-v[1], v[0]]); inl = np.abs((pts - p) @ nrm) < 2.0
        span = np.ptp((pts[inl] - p) @ v) if inl.sum() > 1 else 0; dl = abs(p @ nrm)
        if dl < r * 0.8 or dl > 110: continue
        nn = nrm if (p @ nrm) > 0 else -nrm
        if nn @ np.array([0.7071, -0.7071]) < 0.3: continue
        score = inl.sum() * (span > 60)
        if best is None or score > best[0]: best = (score, nn, dl)
    if best is not None and best[0] >= 35: LINE[k] = [np.arctan2(best[1][1], best[1][0]), best[2], 0]
ok = ~np.isnan(LINE[:, 0])
med = np.median(LINE[ok, 1]); ok &= np.abs(LINE[:, 1] - med) < 12                  # drop stray lines (another stroke)
print("silhouette found", int(ok.sum()), "of", N, "d_out median", round(float(med), 1))
for j in (0, 1): LINE[:, j] = sm(np.interp(idx, idx[ok], LINE[ok, j]))
for j in range(2): C[:, j] = sm(C[:, j], 3, 0.7)
# ---- 2. cylinder pose per frame
POSE = []
for k in range(N):
    nang, dout = LINE[k, 0], LINE[k, 1]; n = np.array([np.cos(nang), np.sin(nang)]); a = np.array([-n[1], n[0]])
    G = GG[k]; rp = float(np.linalg.norm(G.T @ a))                                   # true radius = the axial extent (never foreshortened)
    Rc = RFAC * rp; sth = np.clip((Rc - dout) / Rc, -0.95, 0.95); thc = float(np.arcsin(sth))
    up = G @ np.array([0.0, -1.0]); un, ua = up @ n, up @ a                           # the asset's "up" on screen, in (n, a)
    phi = float(np.arctan2(un / max(np.cos(thc), 0.2), -ua))                          # its angle on the unrolled sleeve (0 = up the arm)
    POSE.append(dict(c=C[k].copy(), n=n, a=a, R=Rc, thc=thc, rp=rp, phi=phi, dout=dout))
PHI = sm(np.unwrap(np.array([p_['phi'] for p_ in POSE])), 5, 1.0)
for k in range(N): POSE[k]['phi'] = PHI[k]
if dbg: json.dump([{kk: (vv.tolist() if isinstance(vv, np.ndarray) else vv) for kk, vv in p_.items()} for p_ in POSE], open(dbg + "/cyl_pose.json", "w"))

# ---- 3. asset
pp = cv2.imread(R0 + "inputs/sleeve_patch_1420MHz.png", cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
PS = 800; pp = cv2.resize(pp, (PS, PS), interpolation=cv2.INTER_AREA); lum = pp[..., :3].mean(2); pal = pp[..., 3]
SS = 3

def occluders_colour(reg):
    hsv = cv2.cvtColor(reg, cv2.COLOR_BGR2HSV); H, S, V = hsv[..., 0].astype(int), hsv[..., 1].astype(int), hsv[..., 2].astype(int)
    sleeve = ((S < 45) & (V > 150)) | (V < 110) | ((H >= 4) & (H <= 22) & (S >= 110))
    m = cv2.morphologyEx((~sleeve).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n_, lab, st, _ = cv2.connectedComponentsWithStats(m, 8); keep = np.zeros_like(m)
    for i in range(1, n_):
        if st[i, 4] >= 80: keep[lab == i] = 1
    return cv2.dilate(cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)), np.ones((5, 5), np.uint8))

def hair_matte(reg, lab_rr):
    """dark strokes connected to the dark mass outside the drawn label (hair, the arm outline), plus their continuation across the drawn ring.
    lab_rr = per-pixel radius in the drawn label's own asset coords (1.0 = its outer edge)."""
    g = cv2.cvtColor(reg, cv2.COLOR_BGR2GRAY); dark = (g < 90).astype(np.uint8)
    ringz = ((lab_rr > 0.72) & (lab_rr < 1.04)).astype(np.uint8)
    d2 = dark * (1 - ringz); n_, lab, st, _ = cv2.connectedComponentsWithStats(d2, 8)
    outside = lab_rr > 1.04; occ = np.zeros_like(dark)
    for i in range(1, n_):
        m = lab == i
        if (m & outside).any(): occ[m] = 1
    # strands that cross the ring: inside pieces touching the ring zone next to where an outside occluder touches it
    touch_out = cv2.dilate(occ, np.ones((3, 3), np.uint8)) & ringz
    near = cv2.dilate(touch_out, np.ones((9, 9), np.uint8))
    inside = lab_rr <= 0.72
    for i in range(1, n_):
        m = lab == i
        if (m & inside).any() and (cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8)) & near).any(): occ[m] = 1
    occ = np.maximum(occ, dark * ringz * cv2.dilate(occ, np.ones((7, 7), np.uint8)))   # the strand pixels on the ring itself
    return occ

tmpd = R0 + "engine/out/dev/tmp/v48_cyl/"; os.makedirs(tmpd, exist_ok=True)
for k in range(N):
    f = F[k].copy(); p_ = POSE[k]; c, n, a, R, thc, rp, phi = p_['c'], p_['n'], p_['a'], p_['R'], p_['thc'], p_['rp'], p_['phi']
    Bx = int(rp * 1.5) + 14; bx0, by0 = int(c[0]) - Bx, int(c[1]) - Bx; BB = 2 * Bx
    reg = f[by0:by0 + BB, bx0:bx0 + BB].copy(); reg_f = reg.astype(np.float32)
    # drawn label coords (for the inpaint and the matte)
    yy, xx = np.mgrid[:BB, :BB].astype(np.float64); rel = np.stack([xx + bx0 - c[0], yy + by0 - c[1]], -1)
    pa = rel @ np.linalg.inv(GG[k]).T; lab_rr = np.hypot(pa[..., 0], pa[..., 1])
    hair = hair_matte(reg, lab_rr); col_occ = occluders_colour(reg)
    occ = np.clip(hair + col_occ, 0, 1).astype(np.float32)
    # erase the drawn label (keep outline/hair/hand pixels): each erased pixel takes the colour just outside the label on its own ray
    # (radial extension: continues the orange band / jacket / outline across the thin gap the compressed decal leaves at the limb)
    erase = (lab_rr < 1.06) & (occ < 0.5)
    rr_safe = np.maximum(lab_rr, 1e-3); out_pa = pa / rr_safe[..., None] * 1.14
    out_px = out_pa @ GG[k].T + np.float64([c[0] - bx0, c[1] - by0])
    ext = cv2.remap(reg, out_px[..., 0].astype(np.float32), out_px[..., 1].astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    base = reg.copy(); base[erase] = ext[erase]
    base = np.where(erase[..., None], cv2.GaussianBlur(base, (0, 0), 0.8), base)
    # supersampled decal render
    sy, sx = np.mgrid[:BB * SS, :BB * SS].astype(np.float64); px = (sx + 0.5) / SS - 0.5 + bx0; py = (sy + 0.5) / SS - 0.5 + by0
    rel = np.stack([px - c[0], py - c[1]], -1); xn = rel @ n; ta = rel @ a
    xa = xn + R * np.sin(thc)                                   # across, from the axis
    front = np.abs(xa) < R * 0.999
    th = np.arcsin(np.clip(xa / R, -0.999, 0.999)); s = R * (th - thc)
    cp, sp = np.cos(phi), np.sin(phi)
    # unrolled sleeve coords (s across, t along: up the arm = -a) -> asset coords (u right, v down), rotated by phi
    ux = (s * cp - (-ta) * sp) / rp; vy = -(s * sp + (-ta) * cp) / rp
    mapx = (ux * 0.5 + 0.5) * PS - 0.5; mapy = (vy * 0.5 + 0.5) * PS - 0.5
    Ls = cv2.remap(lum, mapx.astype(np.float32), mapy.astype(np.float32), cv2.INTER_LINEAR, borderValue=0)
    As = cv2.remap(pal, mapx.astype(np.float32), mapy.astype(np.float32), cv2.INTER_LINEAR, borderValue=0) * front
    limb = (0.92 + 0.08 * np.cos(th)) * front + (1 - front)
    Ls = cv2.resize(Ls, (BB, BB), interpolation=cv2.INTER_AREA); As = cv2.resize(As.astype(np.float32), (BB, BB), interpolation=cv2.INTER_AREA)
    limb = cv2.resize(limb.astype(np.float32), (BB, BB), interpolation=cv2.INTER_AREA) / (0.92 + 0.08 * np.cos(thc))   # 1 at the patch centre
    hsv = cv2.cvtColor(base, cv2.COLOR_BGR2HSV); gr = cv2.cvtColor(base, cv2.COLOR_BGR2GRAY).astype(np.float32)
    wsel = (hsv[..., 1] < 45) & (hsv[..., 2] > 170) & (lab_rr > 1.1) & (lab_rr < 2.0)
    white = np.median(base[wsel].astype(np.float32), axis=0) if wsel.sum() > 30 else np.float32([228, 232, 240])
    dark = np.float32([42, 38, 48])
    # lighting across the patch: the jacket's light just OUTSIDE the drawn label (1.06-1.7 of its radius), spread over it (normalised blur);
    # the label's own content never feeds it
    lite = (lab_rr > 1.06) & (lab_rr < 1.7) & (gr > 150) & (occ < 0.5)
    if lite.sum() > 60:
        wgt = cv2.GaussianBlur(lite.astype(np.float32), (0, 0), 12.0) + 1e-4
        lowv = cv2.GaussianBlur(np.where(lite, gr, 0).astype(np.float32), (0, 0), 12.0) / wgt
        shade = np.clip(lowv / np.median(gr[lite]), 0.9, 1.04)
    else: shade = np.ones(gr.shape, np.float32)
    tt = np.clip((Ls - 0.18) / (0.88 - 0.18), 0, 1)[..., None]
    col = (dark * (1 - tt) + white * tt) * (shade * limb)[..., None]
    # paper grain: from the original outside the drawn label; inside it, borrowed from the jacket one patch-width further out along n
    graw = cv2.cvtColor(reg, cv2.COLOR_BGR2GRAY).astype(np.float32); gn = np.clip(graw / (cv2.GaussianBlur(graw, (0, 0), 2.5) + 1), 0.85, 1.12)
    sh = (-n * rp * 2.2).astype(np.float32); Mt = np.float32([[1, 0, sh[0]], [0, 1, sh[1]]])
    gb = cv2.warpAffine(gn, Mt, (BB, BB), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
    grain = np.where(lab_rr < 1.1, np.clip(gb, 0.92, 1.06), gn)[..., None]
    col = cv2.GaussianBlur(col * (1 + (grain - 1) * 0.6), (0, 0), 0.45)
    wm = (tt[..., 0] > 0.9) & (As > 0.6)                                  # keep the patch's white at the jacket's white level (shading only varies it)
    if wm.sum() > 50: col = col * (float(white.mean()) / max(float(np.percentile(col[wm].mean(1), 70)), 1.0))
    al = cv2.GaussianBlur(As, (0, 0), 0.9) * (1 - cv2.GaussianBlur(occ, (0, 0), 0.7)); al = al[..., None]
    # outside the drawn label's footprint nothing changes except where the decal is; inside, the erased base shows where the decal isn't
    keep_orig = (lab_rr >= 1.06)[..., None] | (occ[..., None] > 0.5)
    under = np.where(keep_orig, reg_f, base.astype(np.float32))
    f[by0:by0 + BB, bx0:bx0 + BB] = np.clip(under * (1 - al) + col * al, 0, 255).astype(np.uint8)
    if dbg and k % 4 == 0:
        x0, y0 = int(c[0]) - 110, int(c[1]) - 110; cv2.imwrite(f"{dbg}/ab_{k:03d}.jpg", np.hstack([F[k][y0:y0 + 220, x0:x0 + 220], f[y0:y0 + 220, x0:x0 + 220]]))
    cv2.imwrite(f"{tmpd}f_{k:05d}.png", f)
subprocess.run([FF, "-v", "error", "-y", "-framerate", f"{fps:g}", "-i", tmpd + "f_%05d.png", "-c:v", "libx264", "-crf", "10", "-preset", "slow",
                "-pix_fmt", "yuv420p", "-r", f"{fps:g}", out], check=True)
for x in os.listdir(tmpd): os.remove(tmpd + x)
os.rmdir(tmpd); print("wrote", out, N, "frames")
