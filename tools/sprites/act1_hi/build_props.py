"""Act I props / tiles at 2x density (0.5 world units per texel) -> assets/sprites/pixellab/act1_hi/ + props.json.
Sources: PixelLab from_style generations (act1_hi/_work/gen/{flowers,props}), approved tiles (tiles_trial/candM_mix, props_paper),
plus hand-authored pieces painted here. Deterministic, 0 gens. Usage: .venv/bin/python -I tools/sprites/act1_hi/build_props.py"""
import os, json, math
import numpy as np
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
A = os.path.join(ROOT, 'assets/sprites/pixellab/act1_hi'); G = os.path.join(A, '_work/gen')
TT = os.path.join(ROOT, 'assets/sprites/pixellab/tiles_trial')
PAL = ['#efe6d2', '#f7f0e0', '#e2d6bd', '#d6c9ae', '#2e2e33', '#4a4a50', '#6b6b72', '#9a9aa2', '#c4c4ca', '#dcdce0']
hx = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)]
PALA = np.array([hx(c) for c in PAL])
PAPER, PHI, PLO, PSP, G0, G1, G2, G3, G4, G5 = range(10)
RAINBOW = ['#ff4d6d', '#ff7a3d', '#ffb02e', '#ffe14d', '#b6e84a', '#4fd06a', '#2ec4a6', '#2bb4e8', '#3b7bff', '#6a5cff', '#a35cff', '#e858d0']
INK = hx('#1b1b22'); BLANK = hx('#fbf8f1')
META = {}
M4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])
def bay(x, y): return (M4[y % 4, x % 4] + 0.5) / 16

def load(p):
    a = np.asarray(Image.open(p).convert('RGBA')).copy(); a[..., 3] = np.where(a[..., 3] >= 128, 255, 0); return a
def idx(a): return ((a[..., None, :3].astype(int) - PALA[None, None]) ** 2).sum(-1).argmin(-1)
def crop(a):
    ys, xs = np.nonzero(a[..., 3]); return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
def blank(w, h): return np.zeros((h, w, 4), np.uint8)
def paste(dst, src, x, y):
    H, W = dst.shape[:2]; x0, y0 = max(0, -x), max(0, -y); src = src[y0:min(src.shape[0], H - y), x0:min(src.shape[1], W - x)]; x, y = max(x, 0), max(y, 0)
    h, w = src.shape[:2]; m = src[..., 3] > 0; dst[y:y + h, x:x + w][m] = src[m]
def save(name, a, anchor=None, frames=1, **kw):
    Image.fromarray(a).save(os.path.join(A, name + '.png'))
    META[name] = {'w': int(a.shape[1]), 'h': int(a.shape[0]), 'frames': frames, **({'anchor': anchor} if anchor else {}), **kw}
def px(a, x, y, c, w=1, h=1):
    a[max(0, y):y + h, max(0, x):x + w] = [*c, 255]
def mix(c, d, k): return [int(round(c[i] + (d[i] - c[i]) * k)) for i in range(3)]

# ---------------------------------------------------------------- flowers (colour = the clue; never rubbed out)
FL_COL = [RAINBOW[0], RAINBOW[2], RAINBOW[11], RAINBOW[8], RAINBOW[10], RAINBOW[3], RAINBOW[6]]
FL_PICK = [0, 1, 2, 3, 4, 10, 22]
def recolour_flower(a, hue):
    a = a.copy(); i = idx(a); h, w = a.shape[:2]; c = hx(hue)
    wid = (a[..., 3] > 0).sum(1); peak = int(wid[:h // 2 + 4].argmax())
    head_end = next((y for y in range(peak, h) if wid[y] <= 4), h // 2)
    dark, lo, hi2 = mix(c, INK, 0.62), mix(c, INK, 0.28), mix(c, [255, 255, 255], 0.5)
    gd, gm, gl, gh = hx('#245a2a'), hx('#3f8a3a'), hx('#5cb04a'), hx('#a6dc8c')
    ys, xs = np.nonzero(a[:head_end, :, 3]); cy, cx = ys.mean(), xs.mean()
    for y in range(h):
        for x in range(w):
            if not a[y, x, 3]: continue
            k = i[y, x]
            if y < head_end:
                col = dark if k in (G0,) else lo if k == G1 else mix(c, INK, 0.12) if k == G2 else c if k in (G3, G4) else hi2
                d = math.hypot(x - cx, (y - cy) * 1.1)
                if d < 2.6 and k != G0: col = hx('#ffd23f') if d > 1.2 else hx('#ff7a1a')
            else: col = gd if k == G0 else gm if k in (G1, G2) else gl if k in (G3, G4) else gh
            a[y, x, :3] = col
    return a, head_end
FW = 32
fl = blank(FW * 6, FW * 7)
for r, (pick, hue) in enumerate(zip(FL_PICK, FL_COL)):
    src = crop(load(os.path.join(G, 'flowers/c%d.png' % pick))); f, he = recolour_flower(src, hue); h, w = f.shape[:2]
    head, stem = f[:he], f[he:]
    for s in range(6):
        fr = blank(FW, FW)
        if s == 5: paste(fr, f, (FW - w) // 2, FW - h)
        else:
            k = (s + 1) / 6.0; sh = max(2, int(round(stem.shape[0] * k))); hh = max(3, int(round(head.shape[0] * (0.35 + 0.65 * k)))); hw = max(3, int(round(w * (0.35 + 0.65 * k))))
            st = stem[stem.shape[0] - sh:]; paste(fr, st, (FW - w) // 2, FW - sh)
            hd = np.asarray(Image.fromarray(head).resize((hw, hh), Image.NEAREST)); paste(fr, hd, (FW - hw) // 2, FW - sh - hh)
        paste(fl, fr, s * FW, r * FW)
save('flowers', fl, anchor=[16, 0], frames=6, rows=7, fw=FW, fh=FW)

# ---------------------------------------------------------------- crate (22 x 18 units)
c = crop(load(os.path.join(TT, 'props_paper/crate.png')))
c = np.asarray(Image.fromarray(c).resize((44, 36), Image.NEAREST)).copy()
save('crate', c, anchor=[0, 0])

# ---------------------------------------------------------------- pillar (16 x 60 units): capital + shaft rows repeated + base
p = crop(load(os.path.join(G, 'props/c0.png'))); ph, pw = p.shape[:2]
cap_h, base_h = 16, 14
shaft = p[cap_h:ph - base_h]; need = 120 - cap_h - base_h
rows = [shaft[(k * 7 + (k // len(shaft)) * 3) % len(shaft)] if False else shaft[k % len(shaft)] for k in range(need)]
pil = np.concatenate([p[:cap_h], np.stack(rows), p[ph - base_h:]], 0)
out = blank(32, 120); x0 = (32 - pw) // 2
if pw > 32: pil = pil[:, (pw - 32) // 2:(pw - 32) // 2 + 32]; x0 = 0
paste(out, pil, x0, 0); save('pillar', out, anchor=[0, 0])

# ---------------------------------------------------------------- spring: rest + squashed, coil tinted with the rainbow (a FUNCTION: it springs)
s = crop(load(os.path.join(G, 'props/c2.png'))); sh_, sw_ = s.shape[:2]
def tint_spring(a):
    a = a.copy(); i = idx(a); h = a.shape[0]
    for y in range(h - 12):
        hue = hx(RAINBOW[(y // 3) % 12])
        for x in range(a.shape[1]):
            if a[y, x, 3] and i[y, x] not in (G0, G1): a[y, x, :3] = mix(hue, [255, 255, 255], 0.35 if i[y, x] in (G5, PHI, PAPER) else 0.0 if i[y, x] in (G3, G4) else 0.0) if i[y, x] != G2 else mix(hue, INK, 0.3)
    return a
coil = [y for y in range(sh_ - 12)]; keep = [coil[int(round(k * (len(coil) - 1) / 15.0))] for k in range(16)]          # 14 units tall: base 12 rows + 16 coil rows
s = s[keep + list(range(sh_ - 12, sh_))]; sh_ = s.shape[0]
rest = tint_spring(s)
sq_rows = [y for y in range(sh_) if y >= sh_ - 12 or y % 4 != 1]            # drop every fourth coil row: squashed
sq = rest[sq_rows]
sp = blank(sw_ * 2, sh_); paste(sp, rest, 0, 0); paste(sp, sq, sw_, sh_ - sq.shape[0])
save('spring', sp, anchor=[sw_ // 2, 0], frames=2, fw=sw_, fh=sh_)

# ---------------------------------------------------------------- thought bubble: flower (the clue) -> light bulb (the idea)
tb = crop(load(os.path.join(G, 'props/c3.png'))); th, tw = tb.shape[:2]
flw = np.asarray(Image.open(os.path.join(A, 'flowers.png')).convert('RGBA'))[0:32, 160:192]
flw = crop(flw)[:15]
def bulb():
    b = blank(12, 17); Y = hx('#ffd23f'); YH = hx('#fff3b0'); YL = hx('#e0a01a'); O = PALA[G0]
    for y in range(11):
        for x in range(12):
            d = math.hypot(x - 5.5, y - 5.2)
            if d < 5.6: px(b, x, y, O if d > 4.6 else YH if (x < 5 and y < 5) else YL if (x > 7 and y > 6) else Y)
    px(b, 4, 10, O, 4, 1); px(b, 3, 11, O, 1, 4); px(b, 8, 11, O, 1, 4); px(b, 4, 11, PALA[G3], 4, 1); px(b, 4, 12, PALA[G2], 4, 1); px(b, 4, 13, PALA[G3], 4, 2); px(b, 4, 15, O, 4, 1); px(b, 5, 16, O, 2, 1)
    return b
th_out = blank(tw * 2, th)
for k, icon in enumerate((flw, bulb())):
    t2 = tb.copy(); ih, iw = icon.shape[:2]
    ys, xs = np.nonzero((idx(tb) == PHI) | (idx(tb) == PAPER)); cx, cy = int(xs.mean()), int(ys.mean()) - 2
    paste(t2, icon, cx - iw // 2, cy - ih // 2); paste(th_out, t2, k * tw, 0)
save('thought', th_out, anchor=[4, 0], frames=2, fw=tw, fh=th)

# ---------------------------------------------------------------- SQUEAK burst (62 x 26 units): jagged, thin graphite line, hatched lower rim
BW, BH = 124, 52
bu = blank(BW, BH)
for y in range(BH):
    for x in range(BW):
        dx, dy = (x + 0.5 - BW / 2) / (BW / 2), (y + 0.5 - BH / 2) / (BH / 2); a_ = math.atan2(dy, dx); d = math.hypot(dx, dy)
        saw = abs(((a_ + math.pi) / (2 * math.pi) * 20 + 0.13) % 1 - 0.5) * 2       # 0 at spike tips' valleys .. 1
        rr = 0.70 + 0.28 * (1 - saw) ** 1.3 * (0.75 + 0.25 * math.sin(a_ * 7 + 1))
        if d < rr:
            edge = rr - d
            col = INK if edge < 0.035 + 0.02 * (dy > 0) else BLANK
            if col is BLANK and dy > 0.15 and edge < 0.16 and (x + y) % 3 == 0: col = PALA[G4]
            if col is BLANK and dy > 0.4 and edge < 0.09 and (x + y) % 3 == 1: col = PALA[G3]
            px(bu, x, y, col)
save('burst', bu, anchor=[62, 26])

# ---------------------------------------------------------------- the graphite wall + the rubbed doorway (22 x 52 units, 4 states)
wsrc = crop(load(os.path.join(G, 'props/c5.png'))); wh, ww = wsrc.shape[:2]
WW, WH = 44, 104
wi_ = idx(wsrc); darkrow = [(np.isin(wi_[y, 4:ww - 4], (G0, G1)).mean()) for y in range(wh)]
mort = [y for y in range(3, wh - 2) if darkrow[y] > 0.6 and darkrow[y] >= darkrow[y - 1] and darkrow[y] >= darkrow[y + 1]]
mort = [y for k, y in enumerate(mort) if k == 0 or y - mort[k - 1] > 4]
print('wall mortar rows', mort, wh)
tile = wsrc[mort[0]:mort[-1], 4:ww - 4]; tw2 = tile.shape[1]; th2 = tile.shape[0]
wall = blank(WW, WH)
for y in range(WH):
    for x in range(WW): wall[y, x] = tile[(y + 2) % th2, (x + (11 if ((y + 2) // th2) % 2 else 0)) % tw2]
wall[:, 0, :3] = PALA[G0]; wall[:, -1, :3] = PALA[G0]; wall[0, :, :3] = PALA[G0]; wall[:, 1, :3] = PALA[G4]; wall[1, 1:-1, :3] = PALA[G5]; wall[:, -2, :3] = PALA[G1]
for k, frac in enumerate([0, 0.34, 0.67, 1]):
    w2 = wall.copy()
    if frac > 0:
        dh = int(round(60 * frac)); dx, dw, dy = 8, 24, WH - dh
        for y in range(dy - 4, WH):
            for x in range(dx, dx + dw):
                arch = 0 if y >= dy else (4 - (dy - y)) - abs(x - (dx + dw / 2 - 0.5)) * 0.35 + 1.5
                edge = min(x - dx, dx + dw - 1 - x, (y - dy) if y >= dy else arch)
                rough = (math.sin(x * 1.3 + y * 0.9) + math.sin(x * 0.37 - y * 1.7) + 2) * 0.8
                if y < dy and arch < 0: continue
                if edge >= rough + 1: w2[y, x, 3] = 0
                elif edge >= rough - 0.5: w2[y, x, :3] = PALA[G5] if bay(x, y) > 0.4 else PALA[PHI]
                elif edge >= rough - 2 and bay(x, y) > 0.5: w2[y, x, :3] = PALA[G4]
    save('wall%d' % k, w2, anchor=[0, 0])

# ---------------------------------------------------------------- colour caps (每一天 都是色彩): the cap tile, coloured-pencil hues
caps = blank(32 * 12, 32)
for k, hue in enumerate(RAINBOW):
    t = load(os.path.join(TT, 'candM_mix/cap%d.png' % (k % 2))).copy(); i = idx(t); c = hx(hue)
    lut = {G0: mix(c, INK, 0.62), G1: mix(c, INK, 0.45), G2: mix(c, INK, 0.28), G3: mix(c, INK, 0.12), G4: c, G5: mix(c, [255, 255, 255], 0.25), PAPER: mix(c, [255, 255, 255], 0.45), PHI: mix(c, [255, 255, 255], 0.6), PLO: mix(c, [255, 255, 255], 0.15), PSP: c}
    for y in range(32):
        for x in range(32):
            if t[y, x, 3]: t[y, x, :3] = lut[int(i[y, x])]
    for x in range(4, 28, 3):                                               # coloured-pencil strokes of the fill
        for y in range(6 + (x % 2) * 2, 26 - (x % 3)):
            if (x + y) % 7 < 4 and t[y, x, 3] and i[y, x] not in (G0, G1): t[y, x, :3] = mix(c, INK, 0.16)
    paste(caps, t, k * 32, 0)
save('caps', caps, anchor=[0, 0], frames=12, fw=32, fh=32)

# ---------------------------------------------------------------- missing-texture tile (16 units): fine checker, a bevel so each lost block reads as a tile
ck = blank(32, 32); MA, MB = hx('#b028c8'), hx('#120814')
for y in range(32):
    for x in range(32):
        c = MA if ((x // 4) + (y // 4)) % 2 == 0 else MB
        if x == 0 or y == 0: c = mix(c, [255, 255, 255], 0.35)
        if x == 31 or y == 31: c = mix(c, [0, 0, 0], 0.45)
        px(ck, x, y, c)
save('chk', ck, anchor=[0, 0])

# ---------------------------------------------------------------- chain links (hyperlink blue / visited purple), 2x: outlined ring with a highlight
def link(c, hi_, vertical):
    w, h = (12, 8); a = blank(w, h); c, hi_ = hx(c), hx(hi_); dk = mix(c, INK, 0.5)
    for y in range(h):
        for x in range(w):
            dx, dy = (x + 0.5 - w / 2) / (w / 2), (y + 0.5 - h / 2) / (h / 2); d = math.hypot(dx, dy)
            din = math.hypot(dx / 0.52, dy / 0.38)
            if d <= 1.0 and din >= 1.0: px(a, x, y, dk if d > 0.78 or din < 1.35 and False else (hi_ if dy < -0.25 and dx < 0.3 else c))
    return np.rot90(a).copy() if vertical else a
for nm, c, hi_ in (('link', '#2b5cff', '#8fb0ff'), ('linkv', '#7a3cff', '#c2a0ff')):
    hH, vV = link(c, hi_, False), link(c, hi_, True)
    o = blank(24, 12); paste(o, hH, 0, 2); paste(o, vV, 14, 0); save(nm, o, anchor=[0, 0], frames=2)

# ---------------------------------------------------------------- sweat drop 2x
sw = blank(10, 14); B0, B1, B2 = hx('#2f6fb0'), hx('#7cc4ff'), hx('#d8f0ff')
for y in range(14):
    for x in range(10):
        r = 1.2 + (y / 13) ** 1.2 * 3.6 if y < 10 else math.sqrt(max(0, 16 - (y - 9.5) ** 2 * 1.1))
        d = abs(x - 4.5)
        if d < r: px(sw, x, y, B0 if d > r - 1.1 or y == 13 else B2 if (x < 4 and 5 < y < 10) else B1)
save('sweat', sw, anchor=[5, 0])

# ---------------------------------------------------------------- torn page edge (the edge of the world), 2x, 180 units tall
rs = np.random.RandomState(5); TH = 360; te = blank(24, TH); w = 9.0; v = 0.0
for y in range(TH):
    v = v * 0.7 + (rs.rand() - 0.5) * 2.2; w = min(20, max(3, w + v)); wi = int(round(w))
    px(te, 0, y, PALA[PAPER], wi, 1)
    for x in range(wi): 
        if bay(x, y) > 0.8 and x > wi - 6: px(te, x, y, PALA[PLO])
    px(te, wi, y, PALA[G3]); 
    if rs.rand() < 0.5: px(te, wi + 1, y, PALA[G4] if rs.rand() < 0.6 else PALA[PHI])
    if rs.rand() < 0.07: px(te, wi + 1, y, PALA[G3], 2 + rs.randint(3), 1)       # torn fibres
save('torn', te, anchor=[0, 0])

# ---------------------------------------------------------------- floor columns: the approved cap untouched; the brick fill gets a cast shadow under the
# cap, pencil hatching that deepens with depth, and the odd toned brick (the fill was flat)
for Hh in (120, 168, 180):
    for v in range(3):
        t = load(os.path.join(TT, 'candM_mix/floor%d_%d.png' % (Hh, v))); i = idx(t); rs = np.random.RandomState(Hh * 7 + v)
        CAP = 32
        for y in range(CAP, Hh):
            d = y - CAP
            for x in range(32):
                k = i[y, x]; lightp = k in (PAPER, PHI, PLO)
                gx = x + v * 32
                if d < 7 and lightp and bay(gx, y) < 1.0 - d * 0.13: t[y, x, :3] = PALA[G4] if d < 2 else PALA[G5] if d < 4 else PALA[PSP]          # cast shadow
                elif lightp:
                    depth = min(1.0, d / 130.0)
                    if (gx + y) % 4 == 0 and bay(gx // 2, y // 2) < 0.2 + depth * 0.9: t[y, x, :3] = PALA[G5] if depth > 0.45 and bay(gx, y) > 0.4 else PALA[PSP]
                    elif depth > 0.25 and bay(gx, y) < (depth - 0.25) * 0.9: t[y, x, :3] = PALA[PLO]
                    elif k == PHI: t[y, x, :3] = PALA[PAPER]
        save('floor%d_%d' % (Hh, v), t, anchor=[0, 0])

# ---------------------------------------------------------------- PAINT / RUN / SHIP props (PixelLab J8 / J9): console (off / on), play button (off / on), cartridge
con = crop(load(os.path.join(G, 'console/c0.png'))); ch_, cw_ = con.shape[:2]
on = con.copy(); px(on, 39, 34, hx('#ff3a3a'), 5, 5); px(on, 40, 35, hx('#ffb0b0'), 3, 3); px(on, 41, 36, [255, 255, 255])
px(con, 40, 35, PALA[G1], 3, 3)
cc = blank(cw_ * 2, ch_); paste(cc, con, 0, 0); paste(cc, on, cw_, 0)
save('console', cc, anchor=[cw_ // 2, 0], frames=2, fw=cw_, fh=ch_, slot_row=17, slot_cx=44.5)
sw_ = crop(load(os.path.join(G, 'console/c2.png'))); sh2, sw2 = sw_.shape[:2]; i2 = idx(sw_)
son = sw_.copy()
for y in range(0, 37):
    for x in range(sw2):
        if not sw_[y, x, 3]: continue
        e = ((x - 44.5) / 27.0) ** 2 + ((y - 19.0) / 19.5) ** 2
        if e < 1.0:
            k = i2[y, x]
            if 27 <= x <= 50 and 8 <= y <= 27 and k in (PAPER, PHI, PLO, PSP): son[y, x, :3] = [255, 255, 255]
            elif k in (G2, G3): son[y, x, :3] = PALA[G4] if k == G2 else PALA[G5]
            elif k == G4: son[y, x, :3] = PALA[PHI]
ss = blank(sw2 * 2, sh2); paste(ss, sw_, 0, 0); paste(ss, son, sw2, 0)
save('switch', ss, anchor=[sw2 // 2, 0], frames=2, fw=sw2, fh=sh2, face=[44.5, 19])
ca = crop(load(os.path.join(G, 'cart/c4.png'))); ica = idx(ca)
ys, xs = np.nonzero(np.isin(ica, (PHI, PAPER)) & (ca[..., 3] > 0))
save('cartridge', ca, anchor=[ca.shape[1] // 2, 0], label=[float(xs.mean()), float(ys.mean())])
print('console', con.shape, 'switch', sw_.shape, 'cart', ca.shape, META['cartridge'])

json.dump(META, open(os.path.join(A, 'props.json'), 'w'), indent=1)
# preview sheet
names = ['console', 'switch', 'cartridge', 'flowers', 'crate', 'pillar', 'spring', 'thought', 'burst', 'wall0', 'wall1', 'wall2', 'wall3', 'caps', 'chk', 'link', 'linkv', 'sweat', 'torn', 'floor180_0', 'floor180_1', 'floor180_2']
ims = [Image.open(os.path.join(A, n + '.png')) for n in names]; W = sum(i.width for i in ims) + 6 * len(ims); Hh = max(i.height for i in ims)
shh = Image.new('RGBA', (W, Hh + 4), (239, 230, 210, 255)); x = 2
for im in ims: shh.alpha_composite(im.convert('RGBA'), (x, 2)); x += im.width + 6
shh.save(os.path.join(A, '_work/props_preview.png')); print('ok', W, Hh)
