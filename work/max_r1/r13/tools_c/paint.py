"""paint.py -- clean anime-style face texture (cylindrical UV, see facemat.py) + eye texture. Pure PIL/numpy/scipy; no image model.
Everything is placed from the model's own geometry (eye openings, lip faces), so paint and shape cannot drift apart."""
import numpy as np, json, os, sys
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TX = sys.argv[1] if len(sys.argv) > 1 else f'{R}/tex'
G = np.load(f'{TX}/face_geo.npz', allow_pickle=True)
PP = json.load(open(f'{R}/tools_c/paint_params.json')) if os.path.exists(f'{R}/tools_c/paint_params.json') else {}
def P(k, d): return PP.get(k, d)
W, H = 4096, 2048
SKIN = np.array([0.970, 0.800, 0.695]); HAIR = np.array(P('hair', [0.085, 0.075, 0.095])); LASH = np.array([0.10, 0.065, 0.065])
YC, Z0, Z1 = float(G['YC']), float(G['Z0']), float(G['Z1'])
def uv_of(x, y, z):
    th = np.arctan2(x, -(y - YC)); return (0.5 + th / (2 * np.pi)) * W, (1 - (z - Z0) / (Z1 - Z0)) * H
def zpx(dz): return dz / (Z1 - Z0) * H            # metres -> pixels (vertical)
MM = zpx(0.001)
tris = G['tris']; tf = G['tri_face']
def mask_of(sel):
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
    for t in tris[sel[tf]]:
        d.polygon([(float(u * W), float((1 - v) * H)) for u, v in t], fill=255)
    return np.array(im) > 0
occ = mask_of(G['occ']) & ~mask_of(G['head'] & ~G['occ'] & ~G['inner']); occ = ndi.gaussian_filter(ndi.binary_opening(occ, iterations=2).astype(float), 1.2 * MM) > 0.5; lips = mask_of(G['lips'] & ~G['inner'] & ~G['occ'])
img = np.ones((H, W, 3)) * SKIN
yy, xx = np.mgrid[0:H, 0:W]
def blend(col, a): 
    global img
    img = img * (1 - a[..., None]) + np.array(col) * a[..., None]
def gblob(cx, cy, sx, sy): return np.exp(-(((xx - cx) / sx) ** 2 + ((yy - cy) / sy) ** 2) / 2)
c1 = G['c1']; Rb = float(G['Rb'])
eyes = []
for i in range(2):
    lab = occ & (np.abs(xx - uv_of(*c1[i])[0]) < 400) & (np.abs(yy - uv_of(*c1[i])[1]) < 300)
    ys, xs = np.where(lab); eyes.append(dict(m=lab, x0=xs.min(), x1=xs.max(), y0=ys.min(), y1=ys.max(), cx=xs.mean(), cy=ys.mean(), side=1 if c1[i][0] > 0 else -1))
    print('eye', i, eyes[-1]['x0'], eyes[-1]['x1'], eyes[-1]['y0'], eyes[-1]['y1'])
ex = [e['cx'] for e in eyes]; ey = np.mean([e['cy'] for e in eyes]); ew = np.mean([e['x1'] - e['x0'] for e in eyes]); eh = np.mean([e['y1'] - e['y0'] for e in eyes])
# ---- soft colour modelling (very low contrast: the shader does the form)
blend([0.96, 0.70, 0.66], P('socket', 0.16) * sum(gblob(e['cx'], e['cy'] - eh * 0.25, ew * 0.75, eh * 0.95) for e in eyes))        # warm socket
for e in eyes: blend([0.97, 0.58, 0.50], P('blush', 0.22) * gblob(e['cx'] + e['side'] * ew * 0.22, e['cy'] + eh * 1.45, ew * 0.62, eh * 0.50))    # cheek blush
mx = W / 2
# ---- lips: drawn from the mouth seam (edges between visible lips and the mouth interior), fitted with a smooth curve
sm = Image.new('L', (W, H), 0); sd = ImageDraw.Draw(sm)
for (u0, v0), (u1, v1) in G['seam']: sd.line([(u0 * W, (1 - v0) * H), (u1 * W, (1 - v1) * H)], fill=255, width=3)
sm = np.array(sm) > 0; cols = np.where(sm.any(0))[0]
ys_ = np.array([np.where(sm[:, c])[0].mean() for c in cols])
xn = (cols - mx) / (0.5 * (cols.max() - cols.min()))
cf = np.polyfit(xn, ys_, 2); cf[1] = 0; cf[0] = min(cf[0], -P('smile_min', 3.6) * MM)        # symmetric
halfw = 0.5 * (cols.max() - cols.min()) * P('mouth_w', 1.0)
XN = (xx - mx) / halfw; SY = np.polyval(cf, np.clip(XN, -1.15, 1.15))
dys = yy - SY                                       # +below the seam
taper = np.clip(1 - np.abs(XN) ** 2.2, 0, 1)
up_t = P('lip_up', 6.0) * MM * np.clip(1 - np.abs(XN) ** 1.6, 0, 1) * (1 + 0.22 * np.exp(-((np.abs(XN) - 0.22) / 0.14) ** 2) - 0.30 * np.exp(-(XN / 0.10) ** 2)); lo_t = P('lip_lo', 11.5) * MM * np.clip(1 - (np.abs(XN) / 0.80) ** 2, 0, 1) ** 0.9
la = np.where(dys < 0, np.clip((up_t + dys) / (0.9 * MM), 0, 1), np.clip((lo_t - dys) / (1.3 * MM), 0, 1)) * (np.abs(XN) < 1.0)
la = ndi.gaussian_filter(la, 0.35 * MM)
blend(P('lip', [0.87, 0.47, 0.42]), la * P('lip_a', 0.72) * np.where(dys < 0, 1.0, 0.85))
blend([0.97, 0.66, 0.60], 0.45 * la * (dys > 0) * np.exp(-((XN / 0.45) ** 2)) * np.clip(dys / np.maximum(lo_t, 1), 0, 1) * np.clip(1.6 - 1.6 * dys / np.maximum(lo_t, 1), 0, 1))       # lower lip lighter in the middle
for sgn in (-1, 1): blend([0.70, 0.44, 0.38], 0.45 * gblob(mx + sgn * halfw * 1.02, SY[0, int(np.clip(mx + sgn * halfw, 0, W - 1))] + 0.3 * MM, 1.8 * MM, 1.3 * MM))   # corner dimples

blend([1.0, 0.80, 0.76], 0.35 * np.exp(-((XN / 0.35) ** 2 + ((dys - lo_t * 0.45) / (0.8 * MM)) ** 2)) * la)                                    # lower-lip sheen
seam = np.exp(-(dys / (P('seam_w', 0.42) * MM)) ** 2) * np.clip((1.06 - np.abs(XN)) / 0.12, 0, 1)
blend(P('seamc', [0.50, 0.22, 0.23]), seam * P('seam_a', 0.9))
lcy = float(np.polyval(cf, 0)); lx = cols; ly = ys_.astype(int); lh = 8 * MM
print('lips', lx.min(), lx.max(), ly.min(), ly.max())
# nose: tiny warm tint on the tip
ny = ey + (lcy - ey) * P('nose_fy', 0.66)
blend([0.97, 0.70, 0.64], 0.10 * gblob(mx, ny - 2 * MM, 8 * MM, 5 * MM))
blend([0.86, 0.64, 0.54], P('nose_sh', 0.35) * gblob(mx, ny + 1.5 * MM, 4.5 * MM, 1.3 * MM))
# r13b nose: defined ball tip (light on top, soft shadow under, two nostril hints, faint wings)
blend([1.0, 0.90, 0.84], P('nose_hi', 0.35) * gblob(mx, ny - 7 * MM, 9.0 * MM, 6.5 * MM))
blend([0.78, 0.56, 0.47], P('nose_under', 0.50) * gblob(mx, ny + 6.0 * MM, 15 * MM, 2.8 * MM))
for sgn in (-1, 1):
    blend([0.58, 0.38, 0.32], P('nostril', 0.42) * gblob(mx + sgn * 9.0 * MM, ny + 4.4 * MM, 3.6 * MM, 1.8 * MM))
    blend([0.88, 0.66, 0.56], P('nose_wing', 0.36) * gblob(mx + sgn * 19 * MM, ny - 2 * MM, 4.0 * MM, 9.0 * MM))
# r13b under-chin shadow on the neck (the chin casts onto the short neck in the concept)
_tc = G['tri_co']; _J = json.load(open(f'{TX}/jaw.json'))
_im = Image.new('I', (W, H), 20000); _d = ImageDraw.Draw(_im)
for _t, _c3 in zip(tris, _tc): _d.polygon([(float(u * W), float((1 - v) * H)) for u, v in _t], fill=int(np.abs(_c3[:, 0]).mean() * 1e5))
_ax = ndi.gaussian_filter(np.array(_im).astype(float) / 1e5, 1.0 * MM); _z = Z0 + (1 - yy / H) * (Z1 - Z0)
_a = _J['jaw_a'] * _J['iod_f']; _b = _J['jaw_b'] * _J['iod_f']; _lv = _J['ze_f'] - _J['jaw_lv'] * _J['iod_f']
_zc = _lv - _b * (1 - np.clip(_ax / _a, 0, 1) ** _J['jaw_n']) ** (1 / _J['jaw_n'])
_zc = np.where(_ax >= _a * 0.97, _lv - 0.02, _zc)
_ns = ndi.gaussian_filter(np.clip((_zc - P('chin_gap', 0.0035) - _z) / 0.004, 0, 1), P('chin_blur', 1.2) * MM)
blend(P('chin_shc', [0.80, 0.57, 0.48]), _ns * (P('chin_sh', 0.34) + 0.36 * np.exp(-np.clip(_zc - _z, 0, 1) / 0.012)))
# ---- freckles
rng = np.random.default_rng(7); fr = np.zeros((H, W))
for k in range(P('freckles', 0)):
    fx = mx + rng.normal(0, ew * 1.05); fy = ey + eh * 1.25 + rng.normal(0, eh * 0.42) - 0.15 * abs(fx - mx) * 0 
    if abs(fx - mx) > ew * 2.2: continue
    fr += gblob(fx, fy, rng.uniform(1.6, 3.2) * MM * 0.33, rng.uniform(1.6, 3.2) * MM * 0.33) * rng.uniform(0.4, 1.0)
blend([0.78, 0.50, 0.40], np.clip(fr, 0, 1) * P('freckle_a', 0.20))
# ---- eyes: lash line, crease, lower line
LASHc = P('lashc', LASH.tolist())
for e in eyes:
    m = e['m']; s = e['side']
    x0, x1, y0, y1 = e['x0'], e['x1'], e['y0'], e['y1']; w = x1 - x0; h = y1 - y0
    pad = int(w * 0.6); sl = (slice(max(0, y0 - pad), y1 + pad), slice(x0 - pad, x1 + pad))
    mm_ = m[sl]; dist = ndi.distance_transform_edt(~mm_)
    X = xx[sl]; Y = yy[sl]
    t = (X - x0) / w if s < 0 else (x1 - X) / w          # 0 at the OUTER corner ... 1 at the inner corner  (s<0: her right eye, outer = low u)
    # upper boundary curve y_top(x), lower y_bot(x)
    cols = np.where(mm_.any(0))[0]; ytop = np.full(mm_.shape[1], np.nan); ybot = np.full(mm_.shape[1], np.nan)
    for c in cols: r = np.where(mm_[:, c])[0]; ytop[c] = r.min(); ybot[c] = r.max()
    idx = np.arange(mm_.shape[1]); ok = ~np.isnan(ytop)
    ytop_f = np.interp(idx, idx[ok], ytop[ok]); ybot_f = np.interp(idx, idx[ok], ybot[ok])
    ymid = (ytop_f + ybot_f) / 2
    upper = (Y - sl[0].start) < ymid[None, :] 
    Tu = P('lash_t', 0.9) * MM * (0.55 + 0.75 * np.clip(1 - t, 0, 1.15) ** 1.2)       # thicker to the outer corner
    a_up = np.clip((Tu - dist) / (0.35 * MM), 0, 1) * upper * (t > -0.16) * (t < 1.04)
    # wing: extend past the outer corner, rising slightly
    a = np.maximum(a_up, mm_.astype(float))
    # lower line: thin, outer 55 %
    Tl = P('lash_lo', 0.55) * MM * np.clip((0.62 - t) / 0.5, 0, 1)
    a_lo = np.clip((Tl - dist) / (0.3 * MM), 0, 1) * (~upper) * (t > -0.05) * 0.75
    a = np.maximum(a, a_lo)
    # crease
    cr_off = P('crease', 2.6) * MM
    a_cr = np.exp(-((dist - Tu - cr_off) / (0.22 * MM)) ** 2) * upper * np.clip((t - 0.02) / 0.15, 0, 1) * np.clip((0.95 - t) / 0.25, 0, 1) * P('crease_a', 0.0)
    sub = img[sl]
    sub[:] = sub * (1 - a_cr[..., None]) + np.array([0.62, 0.36, 0.32]) * a_cr[..., None]
    a = ndi.gaussian_filter(a, 0.12 * MM)
    sub[:] = sub * (1 - a[..., None]) + np.array(LASHc) * a[..., None]
    e['ytop'] = sl[0].start + np.nanmin(ytop)
# ---- brows (drawn as tapered strokes; her right brow (image-left) straighter, her left (image-right) arched)
def stroke(pts, widths, col, alpha=1.0, soft=0.25):
    n = 60; ts = np.linspace(0, 1, n); pts = np.array(pts, float); k = len(pts) - 1
    # Catmull-Rom through pts
    def cr(tt):
        seg = min(int(tt * k), k - 1); u = tt * k - seg
        p0 = pts[max(seg - 1, 0)]; p1 = pts[seg]; p2 = pts[seg + 1]; p3 = pts[min(seg + 2, k)]
        return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)
    c = np.array([cr(t) for t in ts]); wd = np.interp(ts, np.linspace(0, 1, len(widths)), widths)
    d = np.gradient(c, axis=0); nrm = np.stack([-d[:, 1], d[:, 0]], 1); nrm /= np.linalg.norm(nrm, axis=1)[:, None]
    poly = np.concatenate([c + nrm * wd[:, None] / 2, (c - nrm * wd[:, None] / 2)[::-1]])
    x0, y0 = np.floor(poly.min(0)).astype(int) - 20; x1, y1 = np.ceil(poly.max(0)).astype(int) + 20
    SS = 3; im = Image.new('L', ((x1 - x0) * SS, (y1 - y0) * SS), 0)
    ImageDraw.Draw(im).polygon([((px - x0) * SS, (py - y0) * SS) for px, py in poly], fill=255)
    a = np.array(im.resize((x1 - x0, y1 - y0), Image.LANCZOS)) / 255.0
    a = ndi.gaussian_filter(a, soft * MM) * alpha
    sub = img[y0:y1, x0:x1]; sub[:] = sub * (1 - a[..., None]) + np.array(col) * a[..., None]
BROW = P('browc', [0.085, 0.065, 0.06])
for e in eyes:
    s = e['side']; w = e['x1'] - e['x0']; cx = (e['x0'] + e['x1']) / 2
    by = e['ytop'] - P('brow_up', 10.5) * MM
    arch = P('brow_arch_l', 3.0) if s > 0 else P('brow_arch_r', 2.2)
    inner = cx - s * w * P('brow_in', 0.52); outer = cx + s * w * P('brow_out', 0.54)
    th = P('brow_t', 6.6) * MM
    pts = [(inner, by + 1.4 * MM), (cx - s * w * 0.20, by - 0.2 * MM - arch * MM * 0.5), (cx + s * w * 0.30, by - arch * MM), (outer, by + 1.8 * MM - arch * MM * 0.1)]
    stroke(pts, [th * 0.75, th, th * 0.85, th * 0.25], BROW, alpha=P('brow_a', 0.93), soft=0.55)
# ---- scalp / hairline
u = xx / W; th = (u - 0.5) * 360.0; z = Z0 + (1 - yy / H) * (Z1 - Z0)
ath = np.abs(th)
hl = np.interp(ath, [0, 25, 45, 62, 74, 82, 95, 180], P('hairline', [1.581, 1.579, 1.570, 1.546, 1.510, 1.470, 1.445, 1.40]))
a_h = np.clip((z - hl) / 0.006 + 0.5, 0, 1)
a_h = ndi.gaussian_filter(a_h, 1.0 * MM)
blend(HAIR.tolist(), a_h)
os.makedirs(f'{R}/tex', exist_ok=True)
out = Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)); out.save(f'{TX}/face.png')
out.crop((W // 2 - 900, int(ey - 700), W // 2 + 900, int(ey + 900))).resize((900, 800)).save(f'{TX}/face_prev.jpg')
# ================= eye texture
iris = json.loads(str(G['iris'])); ES = 1024
eimg = np.ones((ES, ES, 3)) * np.array([0.985, 0.975, 0.965])
ey_, ex_ = np.mgrid[0:ES, 0:ES]
for k, ir in enumerate(iris):
    c = np.array([ir['c'][0] * ES, (1 - ir['c'][1]) * ES]); up = np.array([ir['up'][0], -ir['up'][1]]); px = np.array([ir['px'][0], -ir['px'][1]])
    up_n = up / np.linalg.norm(up); px_n = px / np.linalg.norm(px)
    r1 = ir['r_half'] * ES / 0.5            # uv radius of sin(phi)=1 if linear
    ri = r1 * P('iris_f', 0.58)
    dx = ex_ - c[0]; dy = ey_ - c[1]
    a_up = dx * up_n[0] + dy * up_n[1]; a_px = dx * px_n[0] + dy * px_n[1]     # coords along world up / world +x
    r = np.hypot(dx, dy) / ri
    def put(col, a):
        global eimg
        eimg = eimg * (1 - a[..., None]) + np.array(col) * a[..., None]
    # sclera shading toward the rim of the opening
    put([0.80, 0.78, 0.82], np.clip((np.hypot(dx, dy) / r1 - 0.75) / 0.5, 0, 1) * 0.5 * (np.hypot(dx, dy) < 0.262 * ES))
    edge = np.clip((1.0 - r) / 0.035, 0, 1)
    t = np.clip(a_up / ri * 0.5 + 0.5, 0, 1)                       # 0 bottom ... 1 top
    body = np.array(P('iris_lo', [0.33, 0.185, 0.105]))[None, None] * (1 - t[..., None]) + np.array(P('iris_hi', [0.055, 0.03, 0.03]))[None, None] * t[..., None]
    eimg = eimg * (1 - edge[..., None]) + body * edge[..., None]
    put(P('iris_ring', [0.07, 0.04, 0.04]), np.clip((r - 0.86) / 0.10, 0, 1) * edge)                 # dark limbal ring
    put([0.03, 0.02, 0.025], np.clip((P('pupil', 0.60) - r) / 0.05, 0, 1))                              # pupil
    # lower crescent glow
    put(P('iris_glow', [0.50, 0.29, 0.17]), np.clip(1 - np.hypot(a_px / ri, (a_up / ri + 0.52) / 0.6) / 0.42, 0, 1) ** 1.5 * 0.55 * edge)
    # top lid shadow on the iris
    put([0.02, 0.012, 0.015], np.clip((a_up / ri - 0.25) / 0.6, 0, 1) * 0.55 * edge)
    # highlights: main upper-left as seen by the viewer (viewer-left = her right = world -x)
    hx, hy = P('hl_x', -0.36), P('hl_y', 0.36)
    put([1, 1, 1], np.clip((P('hl_r', 0.24) - np.hypot(a_px / ri - hx, a_up / ri - hy)) / 0.03, 0, 1))
    put([1, 1, 1], np.clip((0.09 - np.hypot(a_px / ri + hx * 0.9, a_up / ri + hy * 1.1)) / 0.03, 0, 1) * 0.9)
Image.fromarray((np.clip(eimg, 0, 1) * 255 + 0.5).astype(np.uint8)).save(f'{TX}/eye.png')
print('PAINT_OK')
