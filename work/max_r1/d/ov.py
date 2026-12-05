"""ov.py EVALDIR [prefix=tex] : align eval renders (PREFIX_*.png) to the r2 turnaround views by maximising skin-mask overlap
(scale from the front view, then translation per view), write al_*.png (1024, r2 framing), ov_sheet.jpg; prints skin IoU per view."""
import sys, numpy as np
from PIL import Image, ImageFilter
T = '/home/jade/Documents/vibesong/assets/concepts/max_turn_r1/'; E = sys.argv[1]; PX = sys.argv[2] if len(sys.argv) > 2 else 'tex'
def skin(a):
    a = a.astype(float); R, G, B = a[..., 0], a[..., 1], a[..., 2]; return (R > 140) & (G > 80) & (B > 50) & (R - B > 30) & (R - G > 12)
def best_shift(A, B):
    """integer shift (dx,dy) of B maximising overlap with A (same size), via FFT correlation"""
    c = np.fft.irfft2(np.fft.rfft2(A) * np.conj(np.fft.rfft2(B)), A.shape); i = np.unravel_index(np.argmax(c), c.shape); dy, dx = i
    if dy > A.shape[0] // 2: dy -= A.shape[0]
    if dx > A.shape[1] // 2: dx -= A.shape[1]
    return dx, dy, c[i]
def fit(rm, gi, scales):
    N = 256; A = np.asarray(Image.fromarray((rm * 255).astype('uint8')).resize((N, N), Image.BILINEAR)).astype(float) / 255; best = None
    for s in scales:
        g = gi.resize((max(8, int(gi.width * s)), max(8, int(gi.height * s))), Image.BICUBIC); can = Image.new('RGB', (1024, 1024), (70, 70, 70)); can.paste(g, ((1024 - g.width) // 2, (1024 - g.height) // 2))
        Bm = np.asarray(Image.fromarray((skin(np.asarray(can)) * 255).astype('uint8')).resize((N, N), Image.BILINEAR)).astype(float) / 255
        dx, dy, c = best_shift(A, Bm); iou = c / (A.sum() + Bm.sum() - c + 1e-9)
        if best is None or iou > best[0]: best = (iou, s, dx * 4, dy * 4)
    return best
def place(gi, s, dx, dy):
    g = gi.resize((int(gi.width * s), int(gi.height * s)), Image.BICUBIC); can = Image.new('RGB', (1024, 1024), (70, 70, 70)); can.paste(g, ((1024 - g.width) // 2 + dx, (1024 - g.height) // 2 + dy)); return can
rows = []; s0 = None
for v in ('front', 'q34_l', 'q34_r', 'profile_l', 'profile_r', 'back'):
    r = Image.open(T + f'head_{v}.png').convert('RGB'); gi = Image.open(E + f'/{PX}_{v}.png').convert('RGB'); rm = skin(np.asarray(r))
    if v == 'front':
        b = fit(rm, gi, np.arange(0.6, 2.4, 0.04)); b = fit(rm, gi, np.arange(b[1] - 0.04, b[1] + 0.041, 0.008)); s0 = b[1]
    elif v == 'back': b = (0, s0, 0, 0)
    else: b = fit(rm, gi, [s0])
    al = place(gi, b[1], b[2], b[3])
    if v != 'back':     # refine translation at full res +-6 px
        bm = None
        for ddx in range(-6, 7, 2):
            for ddy in range(-6, 7, 2):
                m = skin(np.asarray(place(gi, b[1], b[2] + ddx, b[3] + ddy))); i = (m & rm).sum() / ((m | rm).sum() + 1e-9)
                if bm is None or i > bm[0]: bm = (i, ddx, ddy)
        b = (bm[0], b[1], b[2] + bm[1], b[3] + bm[2]); al = place(gi, *b[1:])
    print(v, 'IoU %.3f scale %.3f shift %d %d' % b); al.save(E + f'/al_{v}.png')
    ed = Image.fromarray((skin(np.asarray(al)) * 255).astype('uint8')).filter(ImageFilter.FIND_EDGES).point(lambda p: 255 if p > 40 else 0).filter(ImageFilter.MaxFilter(3))
    ov = r.copy(); ov.paste((255, 0, 0), mask=ed)
    row = Image.new('RGB', (3072, 1024)); row.paste(r, (0, 0)); row.paste(al, (1024, 0)); row.paste(ov, (2048, 0)); rows.append(row.resize((1152, 384)))
sh = Image.new('RGB', (1152 * 2, 384 * 3))
for i, r in enumerate(rows): sh.paste(r, ((i % 2) * 1152, (i // 2) * 384))
sh.save(E + f'/ov_sheet_{PX}.jpg', quality=90)
