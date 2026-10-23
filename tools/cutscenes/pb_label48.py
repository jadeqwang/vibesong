"""v4.8 (unit v48_patch06 round 3, Jade 10-22: "you can actually kinda see where the circle is supposed to go under the painted disc, and how the
circle becomes a half circle depending on where the arm is"): no pasted disc. The take's own drawn label already wraps, gets cut by her hair and
hand and turns into a half circle at the right moments; we keep it and only rewrite its text.
  - per frame, the label's VISIBLE interior = the white region inside its own drawn ring (white px within the label's tracked disc, the component
    nearest the centre, holes = the old text filled), plus old-text strokes that touch the ring; nothing outside it is ever touched;
  - the old text is cleared with the label's own white (normalised blur of its white px: the drawing's shading and grain stay);
  - "1420 MHz" (the strokes of inputs/sleeve_patch_1420MHz.png) is mapped on the arm as a cylinder (pose from pb_cyl48's cyl_pose.json: centre,
    axis, limb angle, text rotation), so near the arm's edge it compresses and runs off the visible edge instead of squeezing inside;
  - the text is clipped to the visible interior (her hair, hand and the ring stay exactly as drawn), softened like pencil, ink tone from the drawing.
    $OSPY tools/cutscenes/pb_label48.py IN.mp4 TRACK_DIR OUT.mp4 [--erode=3] [--tscale=0.82] [--margin=5] [--debug=DIR]
TRACK_DIR holds track_ecc.json + track_rot.json (pb_sewn48 --debug) and cyl_pose.json (pb_cyl48 --debug)."""
import sys, os, json, subprocess, cv2, numpy as np
from scipy.ndimage import binary_fill_holes
FF = "/home/jade/Documents/vibesong/.venv/lib/python3.12/site-packages/imageio_ffmpeg/binaries/ffmpeg-linux-x86_64-v7.0.2"
R0 = "/home/jade/Documents/vibesong/"
a_ = [x for x in sys.argv[1:] if not x.startswith('--')]; o = dict((x[2:].split('=', 1) + [''])[:2] for x in sys.argv[1:] if x.startswith('--'))
src, tdir, out = a_[0], a_[1].rstrip('/') + '/', a_[2]; dbg = o.get('debug'); ERODE = int(o.get('erode', 3)); TSCALE = float(o.get('tscale', 0.82)); MARGIN = float(o.get('margin', 5))
if dbg: os.makedirs(dbg, exist_ok=True)
cap = cv2.VideoCapture(src); fps = cap.get(cv2.CAP_PROP_FPS); F = []
while True:
    ok, f = cap.read()
    if not ok: break
    F.append(f)
N = len(F)
E = json.load(open(tdir + "track_ecc.json")); RT = json.load(open(tdir + "track_rot.json")); CP = json.load(open(tdir + "cyl_pose.json"))
Pm = np.array(E["P"]); k0 = E["k0"]; psi0 = E["psi0"]; X = np.array(RT["X"]); c0 = X[k0, :2]
Q = np.float64([[X[k0, 2], X[k0, 3]], [X[k0, 3], X[k0, 4]]]); ev, V = np.linalg.eigh(Q); Mq0 = V @ np.diag(np.sqrt(ev)) @ V.T
cs, sn = np.cos(np.deg2rad(psi0)), np.sin(np.deg2rad(psi0)); G0 = Mq0 @ np.float64([[cs, -sn], [sn, cs]]) * 1.25

pp = cv2.imread(R0 + "inputs/sleeve_patch_1420MHz.png", cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
PS = 800; pp = cv2.resize(pp, (PS, PS), interpolation=cv2.INTER_AREA); lum = pp[..., :3].mean(2)
yy_, xx_ = np.mgrid[:PS, :PS]; rr_ = np.hypot(xx_ - PS / 2, yy_ - PS / 2) / (PS / 2)
TXT = (np.clip((0.6 - lum) / 0.4, 0, 1) * (rr_ < 0.76)).astype(np.float32)        # the text strokes only (soft-edged), no ring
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

SS = 3; tmpd = R0 + "engine/out/dev/tmp/v48_label/"; os.makedirs(tmpd, exist_ok=True)
prev_area = None; stats = []
for k in range(N):
    f = F[k].copy(); Wk = Pm[k].reshape(2, 3); cl = Wk[:, :2] @ c0 + Wk[:, 2]; G = Wk[:, :2] @ G0
    rp0 = float(np.sqrt(abs(np.linalg.det(G)))); B = int(rp0 * 1.6) + 6; x0, y0 = int(cl[0]) - B, int(cl[1]) - B; BB = 2 * B
    roi = f[y0:y0 + BB, x0:x0 + BB].copy(); hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV); g = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    yy, xx = np.mgrid[:BB, :BB].astype(np.float64); pa = np.stack([xx + x0 - cl[0], yy + y0 - cl[1]], -1) @ np.linalg.inv(G).T
    rr = np.hypot(pa[..., 0], pa[..., 1])
    # ---- 1. the label's visible interior
    white = ((hsv[..., 1] < 55) & (hsv[..., 2] > 175) & (rr < 0.97)).astype(np.uint8)
    white = cv2.morphologyEx(white, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    n_, lab, st, cen = cv2.connectedComponentsWithStats(white, 4); best, bi = -1e9, 0
    for i in range(1, n_):
        if st[i, 4] < 150: continue
        sc = st[i, 4] - 3 * np.hypot(cen[i, 0] - B, cen[i, 1] - B)
        if sc > best: best, bi = sc, i
    area_disc = np.pi * (rp0 * 0.8) ** 2
    if bi == 0 or st[bi, 4] < 0.12 * area_disc:                      # label hidden (her hand passes): leave the frame untouched
        stats.append(0); cv2.imwrite(f"{tmpd}f_{k:05d}.png", f); continue
    I = binary_fill_holes(lab == bi)
    Ic = cv2.morphologyEx(I.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)).astype(bool)
    dark = g < 120
    # the whole text field inside the ring is rewritten (not just its dark px: the old strokes' soft grey edges ghosted through)
    occ = np.clip(hair_matte(roi, rr) + occluders_colour(roi), 0, 1).astype(bool)   # hair / outline / hand / pencil over the label
    # (r4, Jade: "trim some of the white space around it so that the original black ring is not blocked") the writable region is the label's
    # interior as bounded by its OWN drawn ring (white region, text holes filled), eroded INSIDE the ring's inner edge by ERODE px; drawn ring
    # strokes (dark px outside that core) are never written. Hair/hand/pencil mattes are excluded as before.
    occ = np.clip(hair_matte(roi, rr) + occluders_colour(roi), 0, 1).astype(bool)
    inner = binary_fill_holes(cv2.morphologyEx(I.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)))
    # old text strokes that touch the ring leave bays the hole-fill can't close: the interior is the convex hull of the white region
    # (the visible label is convex, a disc or a disc cut by the arm's edge); hair/hand are removed below by the mattes
    # (r5) plus the small white pockets between old-text strokes and the ring (separate components), so the hull reaches the ring all round
    # (pockets = white components fully enclosed inside the label: computed on the UNclipped white, so the jacket's white just outside the
    # ring, which runs off far beyond the label, never counts)
    wfull = ((hsv[..., 1] < 55) & (hsv[..., 2] > 175)).astype(np.uint8)
    npk, lpk, spk, _ = cv2.connectedComponentsWithStats(wfull, 4)
    pock = np.zeros_like(inner)
    for i in range(1, npk):
        m = lpk == i
        if 12 <= spk[i, 4] and rr[m].max() < 0.98 and not (m & I).any(): pock |= m
    ys_, xs_ = np.where(inner | pock); hull = cv2.convexHull(np.stack([xs_, ys_], 1).astype(np.int32))
    hm = np.zeros(inner.shape, np.uint8); cv2.fillConvexPoly(hm, hull, 1); inner = hm.astype(bool)
    # (r5, Jade: "trim a little bit more white so that the white doesn't directly cut into the orange stripe and we can see the original black
    # border") write only where the original is label interior, at least MARGIN px from any orange px and from any dark px that isn't old text
    # (the ring/border, hair): distance transform from that barrier.
    hsv_o = hsv; orange = (hsv_o[..., 0] >= 4) & (hsv_o[..., 0] <= 24) & (hsv_o[..., 1] >= 90) & (hsv_o[..., 2] >= 130)   # bright orange only (the dark ink can read as dark brown)
    deep = cv2.erode(inner.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * ERODE + 9, 2 * ERODE + 9))).astype(bool)
    # old text = dark px connected to dark px deep inside the label (not touching the outside of the hull)
    nd, ld = cv2.connectedComponents((dark & inner).astype(np.uint8), connectivity=8)
    txt_ids = set(np.unique(ld[dark & deep])) - {0}
    ring_ids = set(np.unique(ld[dark & inner & ~cv2.erode(inner.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)])) - {0}
    oldtxt = np.isin(ld, list(txt_ids - ring_ids)) | (np.isin(ld, list(txt_ids & ring_ids)) & deep)
    in4 = cv2.erode(inner.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))).astype(bool)
    oldtxt = dark & in4                                                  # deeper than 4 px inside the white hull, any dark px is old text
    sat = cv2.dilate(((hsv[..., 1] >= 40) & (hsv[..., 2] >= 110)).astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool)
    occ_col = occluders_colour(roi).astype(bool) & sat                    # hand / pencil (coloured), not the old text's grey anti-aliasing
    occ_hair = hair_matte(roi, rr).astype(bool) & ~in4                     # hair/outline: only at the label's edge (the old text touches the ring and
    # the drawn border = dark strokes that reach OUTSIDE the label's white hull (the ring); loose old-text stubs near the edge are not border
    ndk, ldk = cv2.connectedComponents((dark & ~in4).astype(np.uint8), connectivity=8)
    outer_ids = set(np.unique(ldk[(dark & ~in4) & ~cv2.erode(inner.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~inner])) - {0}
    outer_ids |= set(np.unique(ldk[(dark & ~in4) & (cv2.dilate((~inner).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)])) - {0}
    # ...and of those, only the part hugging the hull's edge (the ring's own inner side, <= 3 px in): old-text stubs that touch the ring and
    # protrude inward are cleared down to the margin
    edge_d = cv2.distanceTransform(inner.astype(np.uint8), cv2.DIST_L2, 5)
    border = np.isin(ldk, list(outer_ids)) & (edge_d <= 3)
    barrier = orange | border | ~inner | occ_hair | occ_col                 # (occ_hair: would otherwise count as 'connected to the outside')
    dist = cv2.distanceTransform((~barrier).astype(np.uint8), cv2.DIST_L2, 5)
    I2 = dist >= MARGIN
    ring_guard = ~I2
    if dbg and k in (9, 38, 57):
        dv = np.zeros(roi.shape, np.uint8); dv[inner] = (60, 60, 60); dv[deep] = (120, 120, 120); dv[oldtxt] = (0, 200, 0); dv[barrier & inner] = (0, 0, 255); dv[I2] = (255, 200, 0)
        cv2.imwrite(f"{dbg}/mask_{k:03d}.png", np.hstack([roi, dv]))
    old = I2
    stats.append(int(I2.sum()))
    # ---- 2. clear the old text with the label's own white (normalised blur of its white px)
    wpx = (I & ~dark).astype(np.float32); wsum = cv2.GaussianBlur(wpx, (0, 0), 4.0) + 1e-4
    fillc = np.stack([cv2.GaussianBlur(roi[..., j].astype(np.float32) * wpx, (0, 0), 4.0) / wsum for j in range(3)], -1)
    grain_src = g.astype(np.float32); gn = np.clip(grain_src / (cv2.GaussianBlur(grain_src, (0, 0), 2.5) + 1), 0.9, 1.08)
    # grain for the cleared px: borrowed from the label's white a few px away (shifted copy), else neutral
    gsh = np.roll(np.roll(gn, 7, 0), 5, 1); wsh = np.roll(np.roll(I & ~dark, 7, 0), 5, 1)
    gfill = np.where(wsh, gsh, 1.0)[..., None]
    base = roi.astype(np.float32)
    W2 = np.clip((dist - MARGIN) / 1.5, 0, 1).astype(np.float32)[..., None]   # feathered INWARD only: 0 at MARGIN px, 1 at MARGIN+1.5
    # old-text stubs left in the margin band (strokes that ran into the ring): painted out with the label's white only (no new text), never
    # within 2 px of the drawn border, never within MARGIN px of the orange band
    d_bor = cv2.distanceTransform((~border).astype(np.uint8), cv2.DIST_L2, 5); d_or = cv2.distanceTransform((~orange).astype(np.uint8), cv2.DIST_L2, 5)
    stub = dark & ~border & inner & (dist < MARGIN + 1.5) & ~occ_hair & ~occ_col
    Ws = (cv2.dilate(stub.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & (d_bor >= 2) & (d_or >= MARGIN) & (edge_d >= 4) & (rr < 0.95)
    W2 = np.maximum(W2, cv2.GaussianBlur(Ws.astype(np.float32), (0, 0), 0.6)[..., None] * (d_bor >= 2)[..., None] * (d_or >= MARGIN)[..., None])
    oldm = W2
    base = base * (1 - oldm) + fillc * gfill * oldm
    # ---- 3. the new text on the cylinder (as pb_cyl48), clipped to the visible interior
    p_ = CP[k]; c = np.array(p_['c']); n = np.array(p_['n']); a = np.array(p_['a']); R = p_['R']; thc = p_['thc']; rp = p_['rp']; phi = p_['phi']
    sy, sx = np.mgrid[:BB * SS, :BB * SS].astype(np.float64); px = (sx + 0.5) / SS - 0.5 + x0; py = (sy + 0.5) / SS - 0.5 + y0
    rel = np.stack([px - c[0], py - c[1]], -1); xn = rel @ n; ta = rel @ a; xa = xn + R * np.sin(thc)
    front = np.abs(xa) < R * 0.999; th = np.arcsin(np.clip(xa / R, -0.999, 0.999)); s = R * (th - thc)
    cp_, sp_ = np.cos(phi), np.sin(phi)
    ux = (s * cp_ - (-ta) * sp_) / (rp * TSCALE); vy = -(s * sp_ + (-ta) * cp_) / (rp * TSCALE)
    T = cv2.remap(TXT, ((ux * 0.5 + 0.5) * PS - 0.5).astype(np.float32), ((vy * 0.5 + 0.5) * PS - 0.5).astype(np.float32), cv2.INTER_LINEAR, borderValue=0) * front
    T = cv2.resize(T.astype(np.float32), (BB, BB), interpolation=cv2.INTER_AREA)
    clip = cv2.GaussianBlur(cv2.erode(I2.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 0.7)   # text 1 px further in
    al = (cv2.GaussianBlur(T, (0, 0), 0.5) * clip)[..., None]
    # ink: the drawing's own dark (median of the ring's px), with the label's shading and grain
    ringpx = dark & (rr > 0.75) & (rr < 1.0) & ~I2
    if ringpx.sum() > 30:
        rp_px = roi[ringpx].astype(np.float32); ink = rp_px[np.argsort(rp_px.mean(1))[:max(5, len(rp_px) // 5)]].mean(0)   # the ring's darkest fifth
    else: ink = np.float32([40, 36, 44])
    wl = np.median(g[I & ~dark]) if (I & ~dark).sum() > 30 else 230.0
    shade = np.clip(cv2.cvtColor(np.clip(fillc, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32) / max(wl, 1), 0.85, 1.05)[..., None]
    inkc = ink * (0.9 + 0.1 * shade) * gn[..., None]
    outr = base * (1 - al) + inkc * al
    f[y0:y0 + BB, x0:x0 + BB] = np.clip(roi.astype(np.float32) * (1 - W2) + outr * W2, 0, 255).astype(np.uint8)
    if dbg and k in (9, 38, 57):                                         # exact proof data (before video encoding): original, new, changed mask, barriers
        np.savez_compressed(f"{dbg}/proof_{k:03d}.npz", orig=roi, new=f[y0:y0 + BB, x0:x0 + BB], changed=(W2[..., 0] > 0.004), orange=orange, border=border)
    if dbg and k % 4 == 0:
        x1, y1 = int(cl[0]) - 110, int(cl[1]) - 110; cv2.imwrite(f"{dbg}/ab_{k:03d}.jpg", np.hstack([F[k][y1:y1 + 220, x1:x1 + 220], f[y1:y1 + 220, x1:x1 + 220]]))
    cv2.imwrite(f"{tmpd}f_{k:05d}.png", f)
print("label interior px per frame:", stats)
subprocess.run([FF, "-v", "error", "-y", "-framerate", f"{fps:g}", "-i", tmpd + "f_%05d.png", "-c:v", "libx264", "-crf", "10", "-preset", "slow",
                "-pix_fmt", "yuv420p", "-r", f"{fps:g}", out], check=True)
for x in os.listdir(tmpd): os.remove(tmpd + x)
os.rmdir(tmpd); print("wrote", out, N, "frames")
