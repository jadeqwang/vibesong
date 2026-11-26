"""Act I background layers at 2x density (0.5 world units per texel), composed from PixelLab pencil art (act1_hi/_work/gen).
  bg_mid.png   1600x256  ruins skyline (aqueduct, temple, tower, colonnade, arch, cypress), tileable, one stop lighter than the foreground
  bg_far.png   1024x144  two rows of hatched hills (two / three stops lighter), tileable
  cloud{0..3}.png        pencil clouds (light)
Deterministic, 0 gens. Usage: .venv/bin/python -I tools/sprites/act1_hi/build_bg.py"""
import os, json
import numpy as np
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
A = os.path.join(ROOT, 'assets/sprites/pixellab/act1_hi'); G = os.path.join(A, '_work/gen')
TT = os.path.join(ROOT, 'assets/sprites/pixellab/tiles_trial')
PAL = ['#efe6d2', '#f7f0e0', '#e2d6bd', '#d6c9ae', '#2e2e33', '#4a4a50', '#6b6b72', '#9a9aa2', '#c4c4ca', '#dcdce0']
PALA = np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in PAL])
PAPER, PHI, PLO, PSP, G0, G1, G2, G3, G4, G5 = range(10)

def load(p):
    a = np.asarray(Image.open(p).convert('RGBA')).copy()
    a[..., 3] = np.where(a[..., 3] >= 128, 255, 0); return a
def idx(a):
    d = ((a[..., None, :3].astype(int) - PALA[None, None]) ** 2).sum(-1); return d.argmin(-1)
def remap(a, m):
    """palette index remap {from: to}; unlisted stay"""
    i = idx(a); lut = np.arange(10)
    for k, v in m.items(): lut[k] = v
    a = a.copy(); a[..., :3] = PALA[lut[i]]; return a
LIGHT1 = {G0: G1, G1: G2, G2: G3, G3: G4, G4: G5}
LIGHT2 = {G0: G2, G1: G3, G2: G4, G3: G4, G4: G5, PSP: PLO}
LIGHT3 = {G0: G3, G1: G4, G2: G4, G3: G5, G4: G5, G5: PAPER, PSP: PLO, PLO: PAPER}
def crop(a):
    ys, xs = np.nonzero(a[..., 3]); return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
def over(dst, src, x, y):
    """alpha-over src at (x, y) top-left, wrapping horizontally"""
    H, W = dst.shape[:2]; h, w = src.shape[:2]
    for sx in range(w):
        dx = (x + sx) % W; col = src[:, sx]; m = col[:, 3] > 0
        y0 = max(0, -y); y1 = min(h, H - y)
        if y1 <= y0: continue
        mm = m[y0:y1]; dst[y + y0:y + y1, dx][mm] = col[y0:y1][mm]
def bayer(x, y):
    M = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]); return (M[y % 4, x % 4] + 0.5) / 16
def fade_left(a, n):
    """sketch runs out: ordered-dither fade to nothing over the left n texels"""
    a = a.copy(); H, W = a.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]
    k = np.clip(xx / n, 0, 1); a[..., 3] = np.where(bayer(xx, yy) < k, a[..., 3], 0); return a
def P(n): return crop(load(os.path.join(TT, 'props_paper', n + '.png')))
def flip(a): return a[:, ::-1].copy()

# ---------------------------------------------------------------- mid: the ruins
W, H, BASE = 1600, 256, 248            # BASE = ground row (texel y) the pieces stand on
mid = np.zeros((H, W, 4), np.uint8)
aq = fade_left(crop(load(os.path.join(G, 'aqueduct/c0.png'))), 56)
aq = flip(fade_left(flip(aq), 26))
tp = crop(load(os.path.join(G, 'temple/c0.png')))
ru = [crop(load(os.path.join(G, 'ruins/c%d.png' % i))) for i in range(4)]
def stand(a, x, sink=0): over(mid, a, x, BASE - a.shape[0] + sink)
# a broken pencil ground line with tufts under everything (drawn first)
rs = np.random.RandomState(7)
x = 0
while x < W:
    n = rs.randint(18, 70)
    if rs.rand() < 0.72: mid[BASE - 2, x:min(W, x + n)] = [*PALA[G3], 255]
    if rs.rand() < 0.35:
        tx = x + rs.randint(0, n)
        for k in range(3):
            if tx + k * 2 < W: mid[BASE - 3 - (k % 2) - (k == 1), (tx + k * 2) % W] = [*PALA[G2], 255]
    x += n + rs.randint(4, 22)
stand(P('cypress'), 28); stand(aq, 70, 6); stand(ru[3], 12, 2)            # cypress + wall in front of where the aqueduct sketch runs out
stand(P('tree'), 372); stand(ru[0], 452, 2)                              # tower
stand(P('column'), 640, 0); stand(tp, 708, 8); stand(flip(P('ruined_wall')), 978)
stand(ru[1], 1090, 2); stand(P('cypress'), 1230); stand(P('cypress'), 1262, 1)
stand(ru[2], 1330, 2); stand(P('boulder'), 1480); stand(flip(P('tree')), 1528)
mid = remap(mid, LIGHT1)
Image.fromarray(mid).save(os.path.join(A, 'bg_mid.png'))

# ---------------------------------------------------------------- far: mounds from the four hill pieces
def mound(a):
    """a hill piece (boxed: flat bottom, vertical sides) -> a mound that comes down to the base at both ends; frame removed"""
    a = crop(a).copy(); h, w = a.shape[:2]
    a = a[:h - 1, 1:w - 1]; h, w = a.shape[:2]                                    # drop the bottom / side frame lines
    top = np.array([np.nonzero(a[:, x, 3])[0].min() if a[:, x, 3].any() else h for x in range(w)])
    xs = np.arange(w); env = h * (1 - np.clip(np.sin(np.pi * (xs + 0.5) / w) * 1.9, 0, 1) ** 0.8)     # dome envelope (rows above it are cut)
    cut = np.maximum(top, env.astype(int))
    for x in range(w):
        a[:cut[x], x, 3] = 0
        if cut[x] > top[x] and cut[x] < h: a[cut[x], x] = [*PALA[G1], 255]        # new silhouette line where the dome cut the hill
    return a
hl = [mound(load(os.path.join(G, 'hills/c%d.png' % i))) for i in range(4)]
FW, FH, FB = 1024, 160, 160
far = np.zeros((FH, FW, 4), np.uint8)
def ridge(seed, amp, base, lut_line, c_hatch, c_deep, tone):
    """a continuous hatched ridge, periodic in FW: paper-filled, light outline, diagonal pencil hatching on the slopes facing away from
    the light (upper left) and in the folds. tone 0..1 scales the amount of hatching."""
    rs = np.random.RandomState(seed); xs = np.arange(FW)
    hgt = np.zeros(FW)
    for k, a in [(2, 1.0), (3, 0.7), (5, 0.45), (9, 0.22), (17, 0.1)]:
        hgt += a * np.sin(2 * np.pi * (k * xs / FW + rs.rand()))
    hgt = (hgt - hgt.min()) / (hgt.max() - hgt.min()); top = (FB - base - 10 - amp * hgt).astype(int)
    slope = np.roll(top, -3) - np.roll(top, 3)                       # > 0: descending to the right (in shade)
    fold = np.zeros(FW)
    for k in (4, 7): fold += np.sin(2 * np.pi * (k * xs / FW + rs.rand()))
    yy, xx = np.mgrid[0:FH, 0:FW]
    d = yy - top[None, :]
    inside = d >= 0
    sl = np.clip(slope[None, :] / 3.0, 0, 1)
    sh = (sl * np.clip(1 - d / 54.0, 0, 1) + 0.22 * np.clip(1 - d / 100.0, 0, 1) + 0.4 * np.clip(fold[None, :], 0, 1) * np.clip((d - 6) / 24.0, 0, 1) * np.clip(1 - (d - 6) / 70.0, 0, 1)) * tone
    hatch = ((xx + yy) % 3 == 0)
    M = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]); by = (M[yy % 4, xx % 4] + 0.5) / 16
    out = np.zeros((FH, FW, 4), np.uint8)
    out[inside] = [*PALA[PAPER], 255]
    m1 = inside & hatch & (sh > by * 0.8); out[m1] = [*PALA[c_hatch], 255]
    m2 = inside & hatch & (sh > 0.8 + by * 0.4); out[m2] = [*PALA[c_deep], 255]
    # contour strokes: short broken lines following the crest a little lower (form)
    for off, ph in ((7, 0.0), (15, 0.5), (26, 0.2)):
        on = (np.sin(2 * np.pi * (xs / 97.0 + ph + seed)) > 0.55) & (slope > 0)
        for x in xs[on]:
            y = top[x] + off + int(2 * np.sin(x / 13.0))
            if 0 <= y < FH: out[y, x] = [*PALA[c_hatch], 255]
    for x in xs:                                                     # outline (broken now and then: a sketch)
        y0, y1 = sorted((top[x], top[(x + 1) % FW]))
        if np.sin(x / 31.0 + seed) > -0.92: out[y0:y1 + 1, x] = [*PALA[lut_line], 255]
    return out, top
back, tb = ridge(3, 62, 26, G4, G5, G4, 1.0)
front, tf = ridge(11, 40, 0, G3, G4, G3, 1.0)
# the back ridge carries a light graphite wash (ordered dots of the darker paper tone): a tonal mass behind the front ridge
yy, xx = np.mgrid[0:FH, 0:FW]
wash = (back[..., 3] > 0) & (idx(back) == PAPER) & ((xx + 2 * yy) % 4 == 0) & (yy % 2 == 0)
back[wash] = [*PALA[PLO], 255]
far[back[..., 3] > 0] = back[back[..., 3] > 0]
far[front[..., 3] > 0] = front[front[..., 3] > 0]
# tiny trees along the crests (far cypress / olive marks)
rs = np.random.RandomState(5)
for top, col, n in ((tb, G4, 16), (tf, G3, 22)):
    x = rs.randint(0, 40)
    for _ in range(n):
        x = (x + rs.randint(14, 90)) % FW; hh = rs.randint(4, 9); y = int(top[x])
        if rs.rand() < 0.6:
            for k in range(hh):
                for dx in ((0,) if (k < 1 or k > hh - 3) else (-1, 0, 1) if hh > 6 and 1 < k < hh - 3 else (0, 1)):
                    far[y - k, (x + dx) % FW] = [*PALA[col], 255]
        else:
            for dx in range(-3, 4):
                for dy in range(0, 5):
                    if dx * dx + (dy - 2) ** 2 * 1.8 < 8: far[y - 2 - dy, (x + dx) % FW] = [*PALA[col], 255]
            far[y - 1:y + 1, x] = [*PALA[col], 255]
Image.fromarray(far).save(os.path.join(A, 'bg_far.png'))

# ---------------------------------------------------------------- clouds
for i in range(4):
    c = remap(crop(load(os.path.join(G, 'clouds/c%d.png' % i))), {G0: G3, G1: G3, G2: G4, G3: G4, PSP: PLO})
    Image.fromarray(c).save(os.path.join(A, 'cloud%d.png' % i)); print('cloud', i, c.shape)

# sky strip: the four clouds, far apart, tileable (drifts slowly in the engine)
SW, SH = 1800, 110
sky = np.zeros((SH, SW, 4), np.uint8)
for i, (x, y) in enumerate([(60, 30), (520, 4), (980, 40), (1420, 12)]):
    c = np.asarray(Image.open(os.path.join(A, 'cloud%d.png' % i)).convert('RGBA')); over(sky, c, x, y)
Image.fromarray(sky).save(os.path.join(A, 'bg_sky.png'))

# preview on paper
pv = Image.new('RGBA', (W, 420), (239, 230, 210, 255))
f = Image.fromarray(far); m = Image.fromarray(mid)
for x in range(0, W, FW): pv.alpha_composite(f, (x, 420 - 160 - 36))
pv.alpha_composite(m, (0, 420 - 256))
pv.alpha_composite(Image.open(os.path.join(A, 'cloud0.png')), (200, 10)); pv.alpha_composite(Image.open(os.path.join(A, 'cloud1.png')), (900, 30))
pv.save(os.path.join(A, '_work/bg_preview.png')); print('ok')
