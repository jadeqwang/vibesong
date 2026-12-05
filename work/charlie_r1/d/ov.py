"""ov.py EVALDIR [prefix=tex] : align eval renders (PREFIX_*.png from eval_views.py) to Charlie's turnaround head views.
Charlie version (charlie_r1): the beige newsboy cap passes the old skin rule, so skin needs (R-G)/(G-B) > 1.28
(cap 0.94-1.26, face 1.31-2.45 on head_front). Scale from the front skin fit, translation per view, q34 yaw picked from
the eval_views sweep (q34_l@15..45). Metrics per view: skin IoU (face/ears/neck), cap IoU, head silhouette IoU
(non-background, rows < 650 i.e. above the chin, so the T-shirt doesn't count). Writes al_*.png, ov_sheet_PREFIX.jpg, scores.json."""
import sys, json, glob, os, numpy as np
from PIL import Image, ImageFilter
T = '/home/jade/Documents/vibesong/assets/concepts/charlie_turn_r1/'; E = sys.argv[1]; PX = sys.argv[2] if len(sys.argv) > 2 else 'tex'
SILROW = 650
import os as _os
NOCAP = _os.environ.get('NOCAP') == '1'   # NOCAP=1: front view compared with head_front_nocap.png (the no-cap model)
def warm(a):
    a = a.astype(float); R, G, B = a[..., 0], a[..., 1], a[..., 2]; return (R > 140) & (G > 80) & (B > 50) & (R - B > 30) & (R - G > 12), (R - G) / np.maximum(G - B, 1)
TH = [1.28]   # cap/skin split on (R-G)/(G-B); fixed 1.28 for the drawing, Otsu per generated model (texture tones differ)
def skin(a, t=None): w, r = warm(a); return w & (r > (TH[0] if t is None else t))
def cap(a, t=None): w, r = warm(a); return w & (r <= (TH[0] if t is None else t))
def otsu(a):
    w, r = warm(a); x = np.clip(r[w], 0.6, 2.6); h, e = np.histogram(x, 100, (0.6, 2.6)); c = (e[:-1] + e[1:]) / 2; best = (0, 1.28)
    for i in range(10, 90):
        w0, w1 = h[:i].sum(), h[i:].sum()
        if w0 < 50 or w1 < 50: continue
        m0, m1 = (h[:i] * c[:i]).sum() / w0, (h[i:] * c[i:]).sum() / w1; v = w0 * w1 * (m0 - m1) ** 2
        if v > best[0]: best = (v, e[i])
    return float(best[1])
def sil(a, bg):
    a = a.astype(float); m = ~(np.abs(a - np.array(bg, float)).max(-1) < 14); m[SILROW:] = False; return m
def below_brim(ra):
    # colour-free face test: per column, rows below the drawing's lowest cap pixel (+6 px); both masks = all warm pixels there
    c = cap(ra); c[SILROW:] = False; m = np.ones(c.shape, bool); ys = np.arange(c.shape[0])[:, None]
    low = np.where(c.any(0), c.shape[0] - 1 - np.argmax(c[::-1], 0), -1); m &= ys > (low[None, :] + 6); return m
def iou(a, b): return float((a & b).sum() / ((a | b).sum() + 1e-9))
def best_shift(A, B):
    c = np.fft.irfft2(np.fft.rfft2(A) * np.conj(np.fft.rfft2(B)), A.shape); i = np.unravel_index(np.argmax(c), c.shape); dy, dx = i
    if dy > A.shape[0] // 2: dy -= A.shape[0]
    if dx > A.shape[1] // 2: dx -= A.shape[1]
    return dx, dy, c[i]
def place(gi, s, dx, dy, bg):
    g = gi.resize((int(gi.width * s), int(gi.height * s)), Image.BICUBIC); can = Image.new('RGB', (1024, 1024), bg); can.paste(g, ((1024 - g.width) // 2 + dx, (1024 - g.height) // 2 + dy)); return can
def fit(rm, gi, scales, bg):
    N = 256; A = np.asarray(Image.fromarray((rm * 255).astype('uint8')).resize((N, N), Image.BILINEAR)).astype(float) / 255; best = None
    for s in scales:
        can = place(gi, s, 0, 0, bg)
        Bm = np.asarray(Image.fromarray((skin(np.asarray(can), TM) * 255).astype('uint8')).resize((N, N), Image.BILINEAR)).astype(float) / 255
        dx, dy, c = best_shift(A, Bm); i = c / (A.sum() + Bm.sum() - c + 1e-9)
        if best is None or i > best[0]: best = (i, s, dx * 4, dy * 4)
    return best
def refine(gi, b, rm, bg):
    bm = None
    for ddx in range(-6, 7, 2):
        for ddy in range(-6, 7, 2):
            m = skin(np.asarray(place(gi, b[1], b[2] + ddx, b[3] + ddy, bg)), TM); i = iou(m, rm)
            if bm is None or i > bm[0]: bm = (i, ddx, ddy)
    return (bm[0], b[1], b[2] + bm[1], b[3] + bm[2])
rows = []; s0 = None; out = {}
fr = np.asarray(Image.open(E + f'/{PX}_front.png').convert('RGB')); TM = otsu(fr) if len(sys.argv) < 4 else float(sys.argv[3]); print('render cap/skin threshold', round(TM, 3), 'drawing', round(otsu(np.asarray(Image.open(T + 'head_front.png').convert('RGB'))), 3))
for v in ('front', 'q34_l', 'q34_r', 'profile_l', 'profile_r', 'back'):
    r = Image.open(T + (f'head_front_nocap.png' if NOCAP and v == 'front' else f'head_{v}.png')).convert('RGB'); ra = np.asarray(r); rm = skin(ra); rbg = tuple(int(x) for x in ra[5, 5])
    cands = sorted(glob.glob(E + f'/{PX}_{v}@*.png')) or [E + f'/{PX}_{v}.png']
    best = None
    for f in cands:
        gi = Image.open(f).convert('RGB'); bg = tuple(int(x) for x in np.asarray(gi)[3, 3])
        if v == 'front':
            b = fit(rm, gi, np.arange(0.6, 2.4, 0.04), bg); b = fit(rm, gi, np.arange(b[1] - 0.04, b[1] + 0.041, 0.008), bg); s0 = b[1]
        elif v == 'back': b = (0, s0, 0, 0)
        elif _os.environ.get('FREESCALE') == '1': b = fit(rm, gi, np.arange(s0 * 0.85, s0 * 1.15, 0.01), bg)   # diagnostic: per-view scale (drawing self-consistency)
        else: b = fit(rm, gi, [s0], bg)
        if v != 'back': b = refine(gi, b, rm, bg)
        if best is None or b[0] > best[0][0]: best = (b, f, gi, bg)
    b, f, gi, bg = best; al = place(gi, *b[1:], bg); aa = np.asarray(al)
    yaw = f.split('@')[1][:-4] if '@' in f else None
    bb = below_brim(ra); sc = dict(skinB=round(iou(warm(aa)[0] & bb, warm(ra)[0] & bb), 3), skin=round(float(b[0]), 3), cap=round(iou(cap(aa, TM), cap(ra)), 3), sil=round(iou(sil(aa, bg), sil(ra, rbg)), 3), scale=round(float(b[1]), 3), shift=[int(b[2]), int(b[3])], yaw=yaw)
    if v == 'back': sc['skin'] = None
    out[v] = sc; print(v, sc); al.save(E + f'/al_{v}.png') if _os.environ.get('FREESCALE') != '1' else None
    ed = Image.fromarray((skin(aa, TM) * 255).astype('uint8')).filter(ImageFilter.FIND_EDGES).point(lambda p: 255 if p > 40 else 0).filter(ImageFilter.MaxFilter(3))
    es = Image.fromarray((sil(aa, bg) * 255).astype('uint8')).filter(ImageFilter.FIND_EDGES).point(lambda p: 255 if p > 40 else 0).filter(ImageFilter.MaxFilter(3))
    ov = r.copy(); ov.paste((0, 160, 255), mask=es); ov.paste((255, 0, 0), mask=ed)
    row = Image.new('RGB', (3072, 1024)); row.paste(r, (0, 0)); row.paste(al, (1024, 0)); row.paste(ov, (2048, 0)); rows.append(row.resize((1152, 384)))
sh = Image.new('RGB', (1152 * 2, 384 * 3))
for i, rw in enumerate(rows): sh.paste(rw, ((i % 2) * 1152, (i // 2) * 384))
SUF = '_free' if _os.environ.get('FREESCALE') == '1' else ''
sh.save(E + f'/ov_sheet_{PX}{SUF}.jpg', quality=90); out['threshold'] = TM; json.dump(out, open(E + f'/scores_{PX}{SUF}.json', 'w'), indent=1)
