"""half1_v4 act1 art (0 gens): the 0:24 hyperlink chain + the 0:28 rainbow stream.
- chain_v4.png: PixelLab chain link (act1_hi/_work/v4/link16/c4.png, from_style job b944c663) tinted by luminance to the hyperlink-blue and
  visited-purple ramps, plus an edge-on link derived from its rim; each pre-rotated (RotSprite-style: 8x nearest, rotate, centre sample)
  into 13 angle buckets -90..+90 step 15. Grid: rows [face blue, edge blue, face purple, edge purple], cols = bucket; cell 20x20, centre anchor.
- rainbow_v4.png: 8-frame loop of the rainbow streaming from Jade's pencil, same canvas (62x52) and registration as
  props_hi/fx_jade_draw_rainbow.png (pencil tip at texel (-2, 22)) so it drops into the same fx quad. Seven bands with per-band
  light / base / shade tones across a rounded ribbon, dark outline, a glint travelling tip -> tail, a 1-texel wave, the tail breaking
  into dithered fragments and sparkles that drift off it.
Usage: .venv/bin/python -I tools/sprites/act1_hi/build_v4.py"""
import os, math
import numpy as np
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
A = os.path.join(ROOT, 'assets/sprites/pixellab/act1_hi'); W4 = os.path.join(A, '_work/v4')
hx = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)
def mix(c, d, k): return c + (d - c) * k
M4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])
def bay(x, y): return (M4[y % 4, x % 4] + 0.5) / 16

# ---------------------------------------------------------------- chain
src = np.asarray(Image.open(os.path.join(W4, 'link16/c4.png')).convert('RGBA')).copy()
ys, xs = np.nonzero(src[..., 3] >= 128); src = src[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; src[..., 3] = np.where(src[..., 3] >= 128, 255, 0)
lum = src[..., :3].astype(float) @ [0.299, 0.587, 0.114]
levels = sorted(set(np.round(lum[src[..., 3] > 0]).astype(int)))
RAMPS = {'b': ['#0c1448', '#1a34a0', '#2b5cff', '#5f86ff', '#9fb8ff', '#e2eaff'], 'v': ['#1c0c44', '#4a1fae', '#7a3cff', '#9d72ff', '#c6a8ff', '#f0e6ff']}
def tint(a, ramp):
    o = a.copy(); L = a[..., :3].astype(float) @ [0.299, 0.587, 0.114]
    for y, x in zip(*np.nonzero(a[..., 3])):
        k = levels.index(min(levels, key=lambda v: abs(v - L[y, x]))); i = round(k * (len(ramp) - 1) / max(1, len(levels) - 1))
        o[y, x, :3] = hx(ramp[i])
    return o
def edge_link(face):
    # edge-on: the ring seen along its plane = a rounded bar as long as the link, rim tones top -> bottom from the face's left side column
    h, w = face.shape[:2]; col = [face[y, w // 2] for y in range(h) if face[y, w // 2, 3]]   # top rim .. bottom rim through the middle
    top = [c for c in col[:3]]; bot = [c for c in col[-2:]]
    rows = [top[0], top[1], bot[0], bot[-1]]   # 4 texels: outline, lit rim, under rim, outline (the wire's own thickness)
    e = np.zeros((len(rows), w, 4), np.uint8)
    for y, c in enumerate(rows):
        x0 = 1 if y in (0, len(rows) - 1) else 0; e[y, x0:w - x0] = c
    for y in range(1, len(rows) - 1): e[y, 0] = e[y, w - 1] = rows[0]   # outlined ends
    return e
def rot(a, deg, S=20):
    up = np.kron(a, np.ones((8, 8, 1), np.uint8)); im = Image.fromarray(up).rotate(deg, resample=Image.NEAREST, expand=True)
    big = Image.new('RGBA', (S * 8, S * 8)); big.alpha_composite(im, ((S * 8 - im.width) // 2, (S * 8 - im.height) // 2))
    b = np.asarray(big); return b[4::8, 4::8].copy()
ANG = list(range(-90, 91, 15))
face = src; edge = edge_link(face)
sheet = np.zeros((20 * 4, 20 * len(ANG), 4), np.uint8)
for r, (ramp, shape) in enumerate([('b', face), ('b', edge), ('v', face), ('v', edge)]):
    t = tint(shape, RAMPS[ramp])
    for c, d in enumerate(ANG): sheet[r * 20:(r + 1) * 20, c * 20:(c + 1) * 20] = rot(t, d)
Image.fromarray(sheet).save(os.path.join(A, 'chain_v4.png'))
print('chain', face.shape, edge.shape, 'levels', levels)

# ---------------------------------------------------------------- rainbow stream
RW, RH, AX, AY = 62, 52, -2, 22
BANDS = ['#ff4d6d', '#ff7a3d', '#ffe14d', '#4fd06a', '#2bb4e8', '#3b7bff', '#a35cff']   # PAL.rainbow picks, red = outer
OUT, WHITE, DEEP = hx('#2a1840'), hx('#ffffff'), hx('#1b1430')
C = np.array([24.0, 45.0]); TIP = np.array([1.0, 21.0]); TAIL = np.array([46.0, 47.0])
ph0 = math.atan2(TIP[1] - C[1], TIP[0] - C[0]); ph1 = math.atan2(TAIL[1] - C[1], TAIL[0] - C[0])
r0, r1 = float(np.hypot(*(TIP - C))), float(np.hypot(*(TAIL - C)))
NF = 8
def width(s): return 5 + 11 * min(1, s / 0.28) - 4 * max(0, (s - 0.8) / 0.2)   # thin at the tip, full ribbon, slight taper at the tail
frames = []
for f in range(NF):
    ph = f / NF
    img = np.zeros((RH, RW, 4), np.uint8); inside = np.zeros((RH, RW), bool)
    for y in range(RH):
        for x in range(RW):
            p = np.array([x + 0.5, y + 0.5]) - C; a = math.atan2(p[1], p[0])
            s = (a - ph0) / (ph1 - ph0)
            if s < -0.02 or s > 1.0: continue
            s = max(0.0, s)
            rc = r0 + (r1 - r0) * s ** 1.7 + 0.9 * math.sin(2 * math.pi * (2.2 * s - ph)) * min(1, s * 4)   # a travelling ripple
            wd = width(s); d = math.hypot(*p) - rc; b = d / wd + 0.5   # 0 inner .. 1 outer
            if b < 0 or b >= 1: continue
            # the tail breaks up: ordered-dither dropout flowing outward
            if s > 0.8 and bay((x + f) // 2, y // 2) < (s - 0.8) / 0.2 * 1.1: continue
            bi = min(6, int((1 - b) * 7)); c = hx(BANDS[bi])
            if b > 0.88: c = mix(c, WHITE, 0.22)           # lit outer rim of the ribbon
            elif b < 0.13: c = mix(c, DEEP, 0.3)           # shaded inner rim
            sb = ((1 - b) * 7) % 1                          # inside one band: its outer texel a touch lighter
            if sb < 0.34 and 0.13 <= b <= 0.88: c = mix(c, WHITE, 0.07)
            elif sb > 0.67 and 0.13 <= b <= 0.88: c = mix(c, DEEP, 0.08)
            g = (s - ((ph * 1.25) % 1.25 - 0.1))             # a glint running tip -> tail
            if abs(g) < 0.04 and b > 0.5: c = mix(c, WHITE, 0.4)
            img[y, x, :3] = np.clip(np.round(c), 0, 255); img[y, x, 3] = 255; inside[y, x] = s <= 0.8
    # dark outline around the ribbon (not where it meets the pencil tip)
    o = img.copy()
    for y in range(RH):
        for x in range(RW):
            if inside[y, x] or img[y, x, 3]: continue
            if any(0 <= y + dy < RH and 0 <= x + dx < RW and inside[y + dy, x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                if x <= 2 and abs(y - AY) < 6: continue
                o[y, x, :3] = OUT; o[y, x, 3] = 255
    img = o
    # sparkles drifting off the ribbon: 4-point stars, size pulsing
    for k in range(4):
        s = ((k / 4 + ph) % 1.0) * 1.05 + 0.08
        if s > 1.08: continue
        a = ph0 + (ph1 - ph0) * min(1, s); rr = r0 + (r1 - r0) * min(1, s) + width(min(1, s)) / 2 + 2 + 6 * max(0, s - 0.85) + (k % 2) * 2
        sx, sy = int(round(C[0] + rr * math.cos(a))), int(round(C[1] + rr * math.sin(a) + 10 * max(0, s - 0.8)))
        big = (f + k) % 3 == 0; col = hx('#fff6c8') if k % 2 else WHITE
        pts = [(0, 0)] + ([(1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2)] if big else [(1, 0), (-1, 0), (0, 1), (0, -1)])
        for dx, dy in pts:
            X, Y = sx + dx, sy + dy
            if 0 <= X < RW and 0 <= Y < RH: img[Y, X, :3] = col if (dx, dy) == (0, 0) or not big or abs(dx) + abs(dy) == 1 else mix(col, hx(BANDS[k + 2]), 0.5); img[Y, X, 3] = 255
    frames.append(img)
strip = np.concatenate(frames, 1)
Image.fromarray(strip).save(os.path.join(A, 'rainbow_v4.png'))
prev = Image.new('RGBA', (RW * NF * 6 + 0, RH * 6), (239, 230, 210, 255)); prev.alpha_composite(Image.fromarray(strip).resize((RW * NF * 6, RH * 6), Image.NEAREST)); prev.save(os.path.join(W4, '_rainbow_prev.png'))
cp = Image.new('RGBA', (sheet.shape[1] * 5, sheet.shape[0] * 5), (239, 230, 210, 255)); cp.alpha_composite(Image.fromarray(sheet).resize((sheet.shape[1] * 5, sheet.shape[0] * 5), Image.NEAREST)); cp.save(os.path.join(W4, '_chain_prev.png'))
print('rainbow', strip.shape)
