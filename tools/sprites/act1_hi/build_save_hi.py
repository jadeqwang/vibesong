"""half1_v4: the save screen (6.7-11, scenes/act1/char_select.js) wall + torches at the 640x360 standard (3 frame px per texel; the
approved layers are 6 px per game pixel). Flag-only: writes media/act5/tex/save02_pl/{bg,flame0,flame1,flame2}.png and MERGES those keys
into save02_pl/layout.json (keeps jade / jade_shadow from build_save02.py --pl-jade; NOTE that tool rewrites layout.json with only its
two keys: re-run this script after it). Panels, type and buttons are the approved art, untouched (copied from save02/bg.png).
Torch: TORCH_SRC (a PixelLab candidate) if set, else the hand-drawn sconce below. 0 gens. Usage: .venv/bin/python -I tools/sprites/act1_hi/build_save_hi.py"""
import os, json, math, sys
import numpy as np
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
SRC = os.path.join(ROOT, 'media/act5/tex/save02'); OUT = os.path.join(ROOT, 'media/act5/tex/save02_pl'); os.makedirs(OUT, exist_ok=True)
TORCH_SRC = sys.argv[1] if len(sys.argv) > 1 else None
T = 3                                   # frame px per texel
bg0 = np.asarray(Image.open(os.path.join(SRC, 'bg.png')).convert('RGB')).copy(); H, W = bg0.shape[:2]; TW, TH = W // T, H // T
def h2(a, b, s=0):
    x = math.sin(a * 127.1 + b * 311.7 + s * 74.7) * 43758.5453; return x - math.floor(x)
M4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])
def bay(x, y): return (M4[y % 4, x % 4] + 0.5) / 16
C = lambda *v: np.array(v, float)
MORTAR, MORT_D = C(13, 18, 50), C(6, 8, 20)
TONES = [C(36, 44, 104), C(31, 38, 92), C(28, 33, 79), C(40, 48, 110)]
HI, SH, SH2 = C(52, 62, 124), C(22, 26, 64), C(17, 21, 56)
BW, BH, MW, MH = 48, 16, 2, 2           # brick period + mortar, texels (approved: 144 x 48 frame px)
TORCH = [150, W - 150]                  # torch centres (frame px), as in build_save02.py
TY = 120                                # flame base y (frame px) in build_save02.py
wall = np.zeros((TH, TW, 3))
for ty in range(TH):
    row = ty // BH; yy = ty % BH; off = (BW // 2) * (row % 2)
    for tx in range(TW):
        col = (tx + off) // BW; xx = (tx + off) % BW
        if yy < MH or xx < MW:
            c = MORT_D if h2(tx, ty, 3) < 0.18 else MORTAR
        else:
            b = h2(col, row, 1); c = TONES[int(b * len(TONES))].copy()
            by, bx = yy - MH, xx - MW; bh, bw = BH - MH, BW - MW
            if by == 0: c = HI if h2(tx, row, 5) > 0.15 else c                         # lit top edge (chipped)
            elif by == 1 and bay(tx, ty) < 0.35: c = (c + HI) / 2
            elif by >= bh - 2: c = SH if by == bh - 2 else SH2                          # shaded underside
            elif bx == 0: c = (c + HI) / 2
            elif bx == bw - 1: c = SH
            else:
                n = h2(tx, ty, 7)
                if n < 0.05: c = SH                                                     # pits
                elif n > 0.965: c = (c + HI) / 2                                        # grit catching the light
                if h2(col, row, 9) < 0.18:                                              # a crack across some bricks
                    cx0 = 6 + int(h2(col, row, 11) * (bw - 16)); k = bx - cx0
                    if 0 <= k < 10 and abs(by - (2 + k // 2 + (k % 3 == 0))) < 1: c = SH2
        wall[ty, tx] = c
# warm torchlight on the wall: ordered-dither pools (no smooth gradients), stronger near each flame
WARM = C(120, 70, 60)
for cx in TORCH:
    tx0, ty0 = cx // T, (TY + 6) // T
    for ty in range(max(0, ty0 - 40), min(TH, ty0 + 40)):
        for tx in range(max(0, tx0 - 40), min(TW, tx0 + 40)):
            d = math.hypot((tx - tx0) / 1.0, (ty - ty0) / 0.9) / 38
            if d < 1 and bay(tx, ty) < (1 - d) ** 1.6 * 0.9: wall[ty, tx] = wall[ty, tx] * 0.72 + WARM * 0.28 * (1.25 - d)
big = np.kron(np.clip(np.round(wall), 0, 255).astype(np.uint8), np.ones((T, T, 1), np.uint8))
# keep the approved panels (gold frames + everything inside them) exactly
gold = np.abs(bg0.astype(int) - [214, 162, 42]).sum(-1) < 30
keep = np.zeros((H, W), bool)
for y0, y1 in [(0, 230), (230, 700)]:
    ys, xs = np.nonzero(gold[y0:y1]); keep[ys.min() + y0:ys.max() + y0 + 1, xs.min():xs.max() + 1] = True
out = np.where(keep[..., None], bg0, big)

# ---------------------------------------------------------------- torch sconce (texel art, drawn at 3 px)
def sconce():
    a = np.zeros((22, 16, 4), np.uint8)
    def px(x, y, c, w=1, h=1): a[y:y + h, x:x + w] = [*np.clip(c, 0, 255).astype(int), 255]
    OUTL, B0, B1, B2, B3 = C(40, 22, 10), C(110, 70, 24), C(170, 118, 36), C(214, 162, 42), C(248, 214, 96)
    R0, R1, R2, R3 = C(90, 14, 30), C(160, 28, 50), C(205, 50, 70), C(240, 120, 130)
    # back plate (bolted, bevelled)
    px(5, 10, OUTL, 6, 12); px(6, 11, B1, 4, 10); px(6, 11, B2, 1, 10); px(9, 11, B0, 1, 10); px(6, 11, B3, 4, 1); px(6, 20, B0, 4, 1)
    px(7, 12, OUTL); px(8, 18, OUTL)                                     # rivets
    # arm + cup
    px(4, 9, OUTL, 8, 3); px(5, 10, B2, 6, 1); px(5, 10, B3, 2, 1); px(10, 10, B0, 1, 1)
    px(3, 6, OUTL, 10, 4); px(4, 7, B2, 8, 2); px(4, 7, B3, 3, 1); px(10, 7, B1, 2, 2); px(4, 8, B1, 8, 1)
    # candle
    px(5, 0, OUTL, 6, 7); px(6, 1, R1, 4, 6); px(6, 1, R2, 1, 6); px(7, 1, R3, 1, 2); px(9, 1, R0, 1, 6); px(6, 1, R2, 4, 1); px(8, 0, R2, 1, 2)
    return a
def flame(f):
    a = np.zeros((14, 12, 4), np.uint8)
    cols = [C(150, 30, 20), C(240, 100, 30), C(255, 180, 50), C(255, 236, 150), C(255, 255, 230)]
    sway = [0, 1, -1][f]; hgt = [11, 12, 10][f]
    for y in range(14):
        k = (13 - y) / hgt
        if k > 1: continue
        w = 4.6 * math.sin(math.pi * min(1, (k + 0.18) / 1.05)) * (1 - 0.35 * k)
        cx = 5.5 + sway * k * k * 1.5
        for x in range(12):
            d = abs(x + 0.5 - cx) / max(0.01, w)
            if d >= 1: continue
            r = max(d, k * 0.9)
            i = 4 if r < 0.25 else 3 if r < 0.45 else 2 if r < 0.68 else 1 if r < 0.86 else 0
            a[y, x] = [*cols[i].astype(int), 255]
    if f == 2: a[1, 7] = [255, 180, 50, 255]                                    # a spark
    return a
lay = json.load(open(os.path.join(OUT, 'layout.json'))) if os.path.exists(os.path.join(OUT, 'layout.json')) else {}
# PixelLab sconce (from_style job 29230440, Jade hi crop as style; act1_hi/_work/v4/torch64/): body = c0 below the wick (row CUT), the
# flame frames = rows above CUT of three candidates (the candidates differ mostly in the flame: a free flicker cycle)
PLT = os.path.join(ROOT, 'assets/sprites/pixellab/act1_hi/_work/v4/torch64'); CUT, FLF = 22, [0, 5, 10]
def ld(i): s = np.asarray(Image.open(os.path.join(PLT, f'c{i}.png')).convert('RGBA')).copy(); s[..., 3] = np.where(s[..., 3] >= 128, 255, 0); return s
o = Image.fromarray(out.astype(np.uint8)).convert('RGBA')
if os.path.isdir(PLT) and not TORCH_SRC:
    body = ld(0); body[:CUT] = 0; X0, Y0 = 16, 5                       # c0 bbox (16, 5, 43, 59)
    TOP = 92                                                            # flame tip y (frame px)
    def put(L, a, cx):
        im = Image.fromarray(a[Y0:59, X0:43]).resize(((43 - X0) * T, (59 - Y0) * T), Image.NEAREST)
        if cx > W // 2: im = im.transpose(Image.FLIP_LEFT_RIGHT)   # the right-hand sconce faces in
        L.alpha_composite(im, (cx - im.width // 2, TOP))
    for cx in TORCH: put(o, body, cx)
    o.convert('RGB').save(os.path.join(OUT, 'bg.png')); lay['bg'] = {'x': 0, 'y': 0, 'w': W, 'h': H}
    for f, ci in enumerate(FLF):
        fl = ld(ci); fl[CUT:] = 0; L = Image.new('RGBA', (W, H))
        for cx in TORCH: put(L, fl, cx)
        a = np.asarray(L)[..., 3]; ys, xs = np.nonzero(a); x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
        L.crop((x0, y0, x1, y1)).save(os.path.join(OUT, f'flame{f}.png')); lay[f'flame{f}'] = {'x': int(x0), 'y': int(y0), 'w': int(x1 - x0), 'h': int(y1 - y0)}
else:
  sc_ = sconce()
  for cx in TORCH:
    im = Image.fromarray(sc_).resize((sc_.shape[1] * T, sc_.shape[0] * T), Image.NEAREST)
    o.alpha_composite(im, (cx - im.width // 2, TY + 6 * 6 - 1 * T))
  o.convert('RGB').save(os.path.join(OUT, 'bg.png')); lay['bg'] = {'x': 0, 'y': 0, 'w': W, 'h': H}
if not (os.path.isdir(PLT) and not TORCH_SRC):
    for f in range(3):
        fl = flame(f); im = Image.fromarray(fl).resize((fl.shape[1] * T, fl.shape[0] * T), Image.NEAREST)
        L = Image.new('RGBA', (W, H));
        for cx in TORCH: L.alpha_composite(im, (cx - im.width // 2 + T // 2, TY + 6 * 6 - 14 * T + 1 * T))
        a = np.asarray(L)[..., 3]; ys, xs = np.nonzero(a); x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
        L.crop((x0, y0, x1, y1)).save(os.path.join(OUT, f'flame{f}.png')); lay[f'flame{f}'] = {'x': int(x0), 'y': int(y0), 'w': int(x1 - x0), 'h': int(y1 - y0)}
json.dump(lay, open(os.path.join(OUT, 'layout.json'), 'w'), indent=1)
prev = Image.open(os.path.join(OUT, 'bg.png')).convert('RGBA')
for f in (0,):
    fl = Image.open(os.path.join(OUT, f'flame{f}.png')); l = lay[f'flame{f}']; prev.alpha_composite(fl, (l['x'], l['y']))
prev.crop((0, 0, 640, 360)).resize((1280, 720), Image.NEAREST).save(os.path.join(ROOT, 'assets/sprites/pixellab/act1_hi/_work/v4/_save_prev.png'))
print('ok', sorted(lay))
