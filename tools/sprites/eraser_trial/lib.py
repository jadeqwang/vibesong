"""Shared helpers for the Eraser PixelLab trial (no engine deps)."""
from PIL import Image
import numpy as np
from collections import Counter
ROOT = '/home/jade/Documents/vibesong/'
T = ROOT + 'assets/sprites/pixellab/eraser_trial/'
FW, FH, AX, AY = 132, 124, 66, 123
FRONT = AX + 52          # rubbing edge x in frame (kaizo.js eOff = 52)
PAPER = (239, 230, 210, 255)

def hard_alpha(im, thr=128):
    a = np.array(im.convert('RGBA')); a[..., 3] = np.where(a[..., 3] >= thr, 255, 0); a[a[..., 3] == 0] = 0
    return Image.fromarray(a)

def rot_clean(im, deg_cw, k=4):
    """rotate with a k-times nearest upscale and per-cell mode downsample (keeps palette)."""
    im = hard_alpha(im); w, h = im.size
    big = im.resize((w * k, h * k), Image.NEAREST).rotate(-deg_cw, Image.NEAREST, expand=True)
    W, H = big.size[0] // k, big.size[1] // k
    a = np.array(big)[:H * k, :W * k].reshape(H, k, W, k, 4).transpose(0, 2, 1, 3, 4).reshape(H, W, k * k, 4)
    out = np.zeros((H, W, 4), np.uint8)
    for y in range(H):
        for x in range(W):
            c = Counter(map(tuple, a[y, x])).most_common(1)[0][0]
            out[y, x] = c
    return Image.fromarray(out)

def place(im, front=FRONT, bottom=AY, size=(FW, FH)):
    """put sprite so its bbox right edge = front and bbox bottom = bottom (feet anchor row)."""
    im = hard_alpha(im); b = im.getbbox(); c = im.crop(b)
    o = Image.new('RGBA', size, (0, 0, 0, 0)); o.alpha_composite(c, (front - c.width + 1, bottom - c.height + 1) if front - c.width + 1 >= 0 else (0, bottom - c.height + 1))
    return o

def sheet(ims, scale=3, cols=None, bg=PAPER):
    cols = cols or len(ims); rows = -(-len(ims) // cols); w = max(i.width for i in ims); h = max(i.height for i in ims)
    s = Image.new('RGBA', (cols * w, rows * h), bg)
    for k, i in enumerate(ims): s.alpha_composite(i.convert('RGBA'), ((k % cols) * w, (k // cols) * h))
    return s.resize((s.width * scale, s.height * scale), Image.NEAREST)

def quantize(ims, n=16, pal_from=None):
    """reduce a list of RGBA frames to one shared n-colour palette (opaque pixels only)."""
    ims = [hard_alpha(i) for i in ims]
    src = pal_from or ims
    px = np.concatenate([np.array(i)[np.array(i)[..., 3] > 0][:, :3] for i in src])
    strip = Image.fromarray(px.reshape(1, -1, 3), 'RGB')
    pal = strip.quantize(n, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    out = []
    for i in ims:
        a = np.array(i); q = np.array(i.convert('RGB').quantize(palette=pal, dither=Image.Dither.NONE).convert('RGB'))
        a[..., :3] = q; a[a[..., 3] == 0] = 0; out.append(Image.fromarray(a))
    return out

def outline_fix(im, dark=(29, 26, 31, 255), lum_thr=70):
    """every opaque pixel that touches transparency (4-neighbour) or the frame's bottom edge becomes the outline colour unless already dark."""
    a = np.array(hard_alpha(im)); op = a[..., 3] > 0
    p = np.pad(op, 1, constant_values=False)
    edge = op & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])
    lum = a[..., :3].astype(int).sum(-1) / 3
    a[edge & (lum > lum_thr)] = dark
    return Image.fromarray(a)

def drop_specks(im, min_px=12):
    """remove detached blobs smaller than min_px."""
    from scipy import ndimage
    a = np.array(hard_alpha(im)); lab, n = ndimage.label(a[..., 3] > 0)
    for k in range(1, n + 1):
        if (lab == k).sum() < min_px: a[lab == k] = 0
    return Image.fromarray(a)
