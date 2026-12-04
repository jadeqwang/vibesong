"""r4_decalA.py WD OUTDIR [IRIS.png]: route A (game-anime) face art authored as clean vector shapes in the front ortho view
(r4_lib.Cam(0, S=2048)), placed from the fitted geometry: lash lines on the visible eye-opening edge (raster of head + eyeballs),
brows / lip line / nose / blush from the character's MediaPipe points (fit/corr.json J3). Canon: image-left brow straight,
image-right slight arch; big crisp eyes; small features; soft cheeks. Writes OUTDIR/decalA.png (RGBA, front frame),
OUTDIR/eye_tex_A.png (eyeball texture in the eyes' front_char_cam UV frame: sclera + iris art), OUTDIR/decalA_info.json."""
import sys, os, json, numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(__file__)); from r4_lib import raster, Cam
from geom import tris
from mp_idx import BROW_L, BROW_R, LIP_IN
WD, OUT = sys.argv[1], sys.argv[2]; IRIS = sys.argv[3] if len(sys.argv) > 3 else None
P = json.loads(os.environ.get('DECAL', '{}'))
os.makedirs(OUT, exist_ok=True)
S = 2048; cam = Cam(0, S=S); MM = S / (2 * cam.half) / 1000.0   # px per mm
HV = np.load(f'{WD}/fit/Head_V.npy'); HT = tris(json.load(open(f'{WD}/Head_F.json')))
EV = np.load(f'{WD}/fit/Eyes_V.npy'); ET = tris(json.load(open(f'{WD}/Eyes_F.json')))
J = np.array(json.load(open(f'{WD}/fit/corr.json'))['J3'])
def px(p):  # world (x,z) -> pixel (X,Y)
    p = np.atleast_2d(p); X, Y, _ = cam.proj(np.c_[p[:, 0], np.zeros(len(p)), p[:, 1]]); return np.c_[X, Y]
zb, tid, bary = raster(*cam.proj(HV), HT, S)
zb, tid, bary = raster(*cam.proj(EV), ET, S, zb, tid, bary, len(HT))
eyevis = tid >= len(HT)
gy, gx = np.mgrid[0:S, 0:S] + 0.5
RGBA = np.zeros((S, S, 4))
def over(cov, rgb, a=1.0):
    cov = np.clip(cov, 0, 1) * a; RGBA[..., :3] = RGBA[..., :3] * (1 - cov[..., None]) + np.array(rgb, float)[None, None] / 255 * cov[..., None]   # premultiplied
    RGBA[..., 3] = RGBA[..., 3] * (1 - cov) + cov
def stroke(pts, rad, aa=1.0, cap=True):
    """coverage of a polyline with per-point radius (px), antialiased"""
    pts = np.asarray(pts, float); rad = np.broadcast_to(np.asarray(rad, float), (len(pts),))
    x0, y0 = (pts.min(0) - rad.max() - 3).astype(int); x1, y1 = (pts.max(0) + rad.max() + 3).astype(int)
    x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, S - 1), min(y1, S - 1)
    qx, qy = gx[y0:y1 + 1, x0:x1 + 1], gy[y0:y1 + 1, x0:x1 + 1]; best = np.full(qx.shape, 1e9)
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]; ab = b - a; L2 = ab @ ab + 1e-12
        t = np.clip(((qx - a[0]) * ab[0] + (qy - a[1]) * ab[1]) / L2, 0, 1)
        d = np.hypot(qx - a[0] - t * ab[0], qy - a[1] - t * ab[1]) - (rad[i] + t * (rad[i + 1] - rad[i]))
        best = np.minimum(best, d)
    cov = np.zeros((S, S)); cov[y0:y1 + 1, x0:x1 + 1] = np.clip(0.5 - best / aa, 0, 1); return cov
def smooth_curve(p, n=60, k=None):
    p = np.asarray(p, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; s /= s[-1]
    t = np.linspace(0, 1, n); deg = k if k is not None else min(3, len(p) - 1)
    cx = np.polyfit(s, p[:, 0], deg); cy = np.polyfit(s, p[:, 1], deg); return np.c_[np.polyval(cx, t), np.polyval(cy, t)], t
INK = tuple(P.get('ink', (42, 31, 31)))
info = {}
# ---------------- eye openings: top/bottom edge per column of the visible eyeball region
lab, nl = ndi.label(eyevis); sizes = ndi.sum(eyevis, lab, range(1, nl + 1)); big = np.argsort(sizes)[::-1][:2] + 1
eyes = {}
for l in big:
    m = lab == l; ys, xs = np.nonzero(m); side = 'L' if xs.mean() > S / 2 + (0.0067 - cam.cx) * MM * 1000 else 'R'
    cols = np.arange(xs.min(), xs.max() + 1); top = np.array([ys[xs == c].min() for c in cols]); bot = np.array([ys[xs == c].max() for c in cols])
    eyes[side] = dict(cols=cols, top=top, bot=bot, x0=xs.min(), x1=xs.max(), cy=ys.mean(), cx=xs.mean())
for side, e in eyes.items():
    cols, top, bot = e['cols'], e['top'].astype(float), e['bot'].astype(float)
    top = ndi.uniform_filter1d(top, 9, mode='nearest'); bot = ndi.uniform_filter1d(bot, 9, mode='nearest')
    n = len(cols); outer_is_right = side == 'L'          # subject left eye = image right; its outer corner is image-right
    s = np.linspace(0, 1, n) if outer_is_right else np.linspace(1, 0, n)   # 0 inner .. 1 outer
    # upper lash: band from the opening edge upwards; thickness inner thin -> outer thick; overlap 1.5 px into the eye edge
    th = (P.get('lash_in', 0.6) + (P.get('lash_out', 2.0) - P.get('lash_in', 0.6)) * np.clip(s / 0.75, 0, 1) ** 0.8) * MM
    up = np.c_[cols, top - th / 2 + 1.5]
    # outer flick: continue past the outer corner, up and out
    oc = up[-1] if outer_is_right else up[0]; dirx = 1 if outer_is_right else -1
    fl = P.get('flick', (2.6, 1.6))
    flick = np.array([oc, oc + [dirx * fl[0] * 0.5 * MM, -fl[1] * 0.35 * MM], oc + [dirx * fl[0] * MM, -fl[1] * MM]])
    pts = np.r_[up, flick[1:]] if outer_is_right else np.r_[flick[::-1][:-1], up]
    rr = np.r_[th / 2, [th[-1] / 2 * 0.7, 0.4]] if outer_is_right else np.r_[[0.4, th[0] / 2 * 0.7], th / 2]
    over(stroke(pts[::3] if len(pts) > 40 else pts, rr[::3] if len(pts) > 40 else rr), INK)
    # lower lash hint: outer 55% of the bottom edge, thin, softer
    sel = s > 0.45
    lo = np.c_[cols[sel], bot[sel] + 0.15 * MM]
    lr = (0.12 + 0.18 * (s[sel] - 0.45) / 0.55) * MM
    over(stroke(lo[::3], lr[::3]), (92, 60, 58), P.get('lower_a', 0.75))
    # lid crease: thin faint line above the outer 60% of the lash
    sel = s > 0.25; cr = np.c_[cols[sel], top[sel] - (P.get('crease', 2.4)) * MM - (s[sel] - 0.25) * 0.6 * MM]
    over(stroke(cr[::4], 0.16 * MM), (150, 100, 92), P.get('crease_a', 0.45))
    # iris placement for the eyeball texture (world mm): centre x at the opening centre, top touching the upper lid
    xm = (cols.min() + cols.max()) / 2; i_mid = n // 2
    H = (bot - top).max(); Dpx = P.get('iris_h', 1.02) * H
    cyp = top[np.argmin(np.abs(cols - xm))] + Dpx * P.get('iris_drop', 0.46)
    e.update(iris_px=[float(xm), float(cyp)], iris_d_px=float(Dpx))
# ---------------- brows from MP brow bands: mirrored-average centreline, then canon shapes
def brow_center(ids):
    U, L = J[ids[:5]][:, [0, 2]], J[ids[5:]][::-1][:, [0, 2]]
    ok = np.isfinite(U).all(1) & np.isfinite(L).all(1); return ((U + L) / 2)[ok]
bR, bL = brow_center(BROW_R), brow_center(BROW_L)     # R = subject right = image left, ordered outer -> inner
MX = float(np.nanmean(J[[1, 4, 5, 6, 168, 197, 195, 0, 17, 152, 13, 14]][:, 0]))
info['midline_x'] = MX
mL = np.c_[2 * MX - bL[:, 0], bL[:, 1]]                 # mirror the left brow onto the right side
def resamp(c, n=12):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; t = np.linspace(0, s[-1], n)
    return np.c_[np.interp(t, s, c[:, 0]), np.interp(t, s, c[:, 1])]
base = (resamp(bR) + resamp(mL)) / 2 + [0, P.get('brow_up', 0.0012)]   # outer -> inner, world (x, z), raised a little
inner, outer = base[-1], base[0]
t = np.linspace(0, 1, 30)                                # 0 outer -> 1 inner
for side in ('R', 'L'):
    straight = side == 'R'                               # canon: image-left (subject right) straight, image-right slight arch
    line = outer[None] + (inner - outer)[None] * t[:, None]
    lift = (0.0006 if straight else P.get('arch', 0.0019)) * np.sin(np.pi * np.clip((t - 0.0) / 0.85, 0, 1)) ** 1.2
    c = line + np.c_[np.zeros_like(t), lift]
    if side == 'L': c = np.c_[2 * MX - c[:, 0], c[:, 1]]
    w = (P.get('brow_tail', 0.55) + (P.get('brow_head', 1.25) - P.get('brow_tail', 0.55)) * t ** 0.7) * MM   # half-width px
    w[-3:] *= [0.92, 0.8, 0.62]
    over(stroke(px(c), w), P.get('brow_ink', (52, 40, 40)), 0.96)
# ---------------- mouth: thin lip line on the seam, small upturned corners, soft lip tint
U = J[LIP_IN[:11]][:, [0, 2]]; Lw = J[LIP_IN[11:]][:, [0, 2]]
seam = np.array(sorted(np.r_[U, Lw].tolist())); seam = seam[np.isfinite(seam).all(1)]
cs, _ = smooth_curve(seam, 40, 2)
cmid = cs.mean(0); half = P.get('mouth_frac', 0.62)
cs = cmid + (cs - cmid) * [half, 1.0]                    # anime mouth: narrower than the 3D lips
k = np.linspace(-1, 1, len(cs)); cs[:, 1] += P.get('smile', 0.0006) * np.abs(k) ** 2.5
lw = (0.22 + 0.2 * (1 - np.abs(k) ** 2)) * MM
over(stroke(px(cs), lw), P.get('lip_ink', (150, 78, 80)), 0.9)
lipc = px(cmid - [0, 0.0028])[0]
d = np.hypot((gx - lipc[0]) / (P.get('lip_w', 7.5) * MM), (gy - lipc[1]) / (P.get('lip_h', 2.2) * MM))
over(np.exp(-d ** 2 * 2.5), (226, 140, 140), P.get('lip_a', 0.28))
# ---------------- nose: one small soft shadow stroke under the tip, image-left side (key light from image-right)
nt = J[2][[0, 2]]; tip = J[1][[0, 2]]
ns = np.array([nt + [-0.0022, 0.0012], nt + [-0.0009, -0.0001], nt + [0.0004, -0.0003]])
over(stroke(px(ns), np.array([0.12, 0.3, 0.12]) * MM), (196, 128, 118), P.get('nose_a', 0.55))
# ---------------- blush: soft ellipses on the cheeks + 3 tiny hatch strokes each
for side, e in eyes.items():
    bx = e['iris_px'][0] + (1 if side == 'L' else -1) * P.get('blush_dx', 1.5) * MM
    by = e['cy'] + P.get('blush_dy', 15.0) * MM
    d = np.hypot((gx - bx) / (P.get('blush_rx', 8.5) * MM), (gy - by) / (P.get('blush_ry', 4.2) * MM))
    over(np.exp(-d ** 2 * 1.6), (240, 136, 140), P.get('blush_a', 0.32))
    if P.get('hatch', 1):
        for j in (-1, 0, 1):
            cx_ = bx + j * 2.1 * MM; seg = np.array([[cx_ + 0.9 * MM, by - 1.0 * MM], [cx_ - 0.9 * MM, by + 1.0 * MM]])
            over(stroke(seg, 0.16 * MM), (226, 110, 118), 0.45)
info['eyes'] = {k: {kk: (vv.tolist() if isinstance(vv, np.ndarray) else vv) for kk, vv in e.items() if kk not in ('cols', 'top', 'bot')} for k, e in eyes.items()}
for k in info['eyes'].values():
    for kk in list(k): k[kk] = float(k[kk]) if np.isscalar(k[kk]) else k[kk]
ST = RGBA.copy(); ST[..., :3] = RGBA[..., :3] / np.maximum(RGBA[..., 3:4], 1e-6)
Image.fromarray((np.clip(ST, 0, 1) * 255).astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'decalA.png'))
# ---------------- eyeball texture in the eyes' UV frame (front_char_cam: u = (x-cx)/ortho+.5, v = (z-cz)/ortho+.5)
fc = json.load(open(f'{WD}/front_char_cam.json')); R = 1024
uu, vv = np.mgrid[0:R, 0:R][::-1] + 0.5    # uu = column, vv = row
wx = (uu / R - 0.5) * fc['ortho'] + fc['cx']; wz = (0.5 - vv / R) * fc['ortho'] + fc['cz']
X = (wx - cam.cx) / cam.half * S / 2 + S / 2; Y = -(wz - cam.cz) / cam.half * S / 2 + S / 2
tex = np.ones((R, R, 3)) * np.array(P.get('sclera', (250, 250, 252))) / 255
# sclera lid shadow: soft blue-grey band under the upper edge
for side, e in eyes.items():
    topf = np.interp(X, e['cols'], ndi.uniform_filter1d(e['top'].astype(float), 9), left=np.nan, right=np.nan)
    dd = (Y - topf) / MM
    sh = np.where(np.isfinite(dd), np.clip(1 - dd / P.get('lidshadow', 2.2), 0, 1), 0) * (np.abs(X - e['cx']) < (e['x1'] - e['x0']) * 0.6)
    tex = tex * (1 - 0.22 * sh[..., None]) + np.array([200, 205, 225]) / 255 * 0.22 * sh[..., None] * 1.0
if IRIS and os.path.exists(IRIS):
    ir = np.asarray(Image.open(IRIS).convert('RGB')).astype(float) / 255; Hh, Ww = ir.shape[:2]
    m_ = ir.mean(2) < 0.97; ys, xs = np.nonzero(m_); icx, icy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    ird = max(xs.max() - xs.min(), ys.max() - ys.min())
for side, e in eyes.items():
    (ix, iy), D = e['iris_px'], e['iris_d_px']
    r = np.hypot(X - ix, Y - iy) / (D / 2)
    if IRIS and os.path.exists(IRIS):
        sx = icx + (X - ix) / (D / 2) * ird / 2; sy = icy + (Y - iy) / (D / 2) * ird / 2
        smp = np.stack([ndi.map_coordinates(ir[..., k], [sy, sx], order=1, mode='nearest') for k in range(3)], -1)
    else:
        rr = r[..., None]
        smp = np.where(rr < 0.36, np.array([20, 12, 12]) / 255, np.array([96, 58, 40]) / 255 * (0.75 + 0.35 * np.clip((Y - iy)[..., None] / (D / 2), -1, 1)))
        hl = np.hypot(X - (ix - 0.22 * D), Y - (iy - 0.2 * D)) < 0.13 * D; smp[hl] = 1
    a = np.clip((1 - r) * D / 2 / 1.2, 0, 1)[..., None]
    tex = tex * (1 - a) + smp * a
Image.fromarray((np.clip(tex, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, 'eye_tex_A.png'))
json.dump(info, open(os.path.join(OUT, 'decalA_info.json'), 'w'), indent=1)
# preview: decal over the guide-style shaded front
prev = np.ones((S, S, 3)) * np.array([246, 222, 206]) / 255
prev[eyevis] = 1
ET_ = np.asarray(Image.open(os.path.join(OUT, 'eye_tex_A.png'))).astype(float) / 255
fcx = ((gx - S / 2) / (S / 2) * cam.half + cam.cx - fc['cx']) / fc['ortho'] + 0.5; fcy = 0.5 - ((S / 2 - gy) / (S / 2) * cam.half + cam.cz - fc['cz']) / fc['ortho']
sm = np.stack([ndi.map_coordinates(ET_[..., k], [fcy * 1024 - .5, fcx * 1024 - .5], order=1) for k in range(3)], -1)
prev[eyevis] = sm[eyevis]
pa = RGBA[..., 3:4]; prev = prev * (1 - pa) + RGBA[..., :3]
Image.fromarray((prev * 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS).save(os.path.join(OUT, 'decalA_prev.png'))
print('DECAL_A', json.dumps(info)[:300])
