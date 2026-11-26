"""In-context mockups at the 640x360 grid (32 px tiles per 16-unit cell). Engine untouched: frames from
engine/out/review/full_v4.8.mp4 are box-downscaled to 320x180 game pixels, NEAREST-upscaled x2 (old tiles = 2x2 blocks),
then the ground region is re-tiled with the cleaned PixelLab tiles.
  Act I  = 27 s: floor x>=132, top y=120 (game px); column origin x = 124 + 16k; variant = k % 3
  Act II = 76 s: grass row y=120..135, dirt below; Act II tiles are shown through the master's grade for untagged art
                 (luma * (1.05, .99, .915)) applied to the COLOUR versions, as the engine would.
Usage: .venv/bin/python -I tools/sprites/tiles_trial/mock.py
"""
import os
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
T = os.path.join(ROOT, 'assets/sprites/pixellab/tiles_trial')
PL = os.path.join(ROOT, 'assets/sprites/pixellab')
PREV = os.path.join(T, 'previews')
PAPER = (239, 230, 210, 255)


def frame(t):
    g = Image.open(os.path.join(T, '_work/frames/g_%d.png' % t)).convert('RGBA')
    return g.resize((640, 360), Image.NEAREST)


def tile(c, n):
    return Image.open(os.path.join(T, c, n + '.png')).convert('RGBA')


def grade(im, k=(1.05, 0.99, 0.915)):
    a = np.asarray(im).astype(float)
    L = a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114
    out = a.copy()
    for k, m in enumerate(k):
        out[..., k] = np.clip(L * m, 0, 255)
    return Image.fromarray(out.astype(np.uint8), 'RGBA')


def hero(name, d='east'):
    im = Image.open(os.path.join(PL, name, 'Idle/rotations/%s.png' % d)).convert('RGBA')
    return im.crop(im.getbbox())


def put_feet(dst, spr, cx, foot_y):
    dst.alpha_composite(spr, (int(cx - spr.width / 2), foot_y - spr.height))


def prop(i, fade=0.0, bg=PAPER, d='props64'):
    im = Image.open(os.path.join(T, '_work/%s/p%d.png' % (d, i))).convert('RGBA')
    im = im.crop(im.getbbox())
    if fade:
        a = np.asarray(im).astype(float)
        for k in range(3):
            a[..., k] = a[..., k] * (1 - fade) + bg[k] * fade
        im = Image.fromarray(a.astype(np.uint8), 'RGBA')
    return im


# ---------------------------------------------------------------- Act I
G1 = (1.02, 0.985, 0.935)   # measured on the Act I floor (paperLo #e2d6bd -> 219,211,200 in the master)


def act1(cand=None, dressing=False, ss=None):
    f = frame(27)
    if cand or ss:
        k = 0
        for x in range(248, 640, 32):
            if ss:
                col = ss_column(ss, 120)
            else:
                col = tile(cand, 'floor120_%d' % (k % 3))
            # paper behind (cap slabs of candB have open corners)
            f.paste((226, 213, 195, 255), (x, 240, min(640, x + 32), 360))
            f.alpha_composite(grade(col, G1), (x, 240))   # the master greys untagged Act I art too
            k += 1
        # the boss's white paint covers the first 16 texels in the frame: restore from the original
        o = frame(27)
        f.paste(o.crop((248, 240, 264, 360)), (248, 240))
    if dressing:
        for i, x, fade in ((14, 452, 0.45), (0, 612, 0.45), (8, 520, 0.0), (3, 585, 0.2), (7, 470, 0.0), (2, 630, 0.0)):
            put_feet(f, grade(prop(i, fade), G1), x, 240)
    for n, x in (('max_v2', 480), ('charlie_v3', 535), ('jade_v2a', 590)):
        put_feet(f, hero(n), x, 240)
    return f


# ---------------------------------------------------------------- Act II
OLD = ((11, 78, 39, 119), (49, 79, 76, 119), (83, 81, 118, 119))   # old hero rects, game px (Max, Charlie, Jade)


def erase_old_heroes(f):
    a = np.asarray(f).copy()
    yr = 140                                             # clean reference row (640 space), above the heroes, below the cubes
    cols = a[yr, :, :3].astype(int)
    xr = min(range(290, 320), key=lambda x: int(a[150:236, x, :3].astype(int).sum()))   # darkest clean column
    rows = a[:, xr, :3].astype(int)
    for (x0, y0, x1, y1) in OLD:
        for y in range(y0 * 2, y1 * 2):
            for x in range(x0 * 2, x1 * 2):
                a[y, x, :3] = np.maximum(rows[y], cols[x])
    return Image.fromarray(a, 'RGBA')


def act2(cand=None, dressing=False, ss=None):
    f = erase_old_heroes(frame(76))
    o = np.asarray(frame(76))
    if cand or ss:
        k = 0
        for x in range(0, 640, 32):
            f.paste((21, 21, 21, 255), (x, 240, x + 32, 272))
            if ss:
                top, fill = ss_tiles(ss)
                f.alpha_composite(grade(top), (x, 240))
                for y in range(272, 360, 32):
                    f.alpha_composite(grade(fill), (x, y))
            else:
                f.alpha_composite(grade(tile(cand, 'grass%d_col' % (k % 3))), (x, 240))
                for r, y in enumerate(range(272, 360, 32)):
                    f.alpha_composite(grade(tile(cand, 'dirt%d_col' % ((k + r) % 2))), (x, y))
            k += 1
        # keep the bright overlay marks (pedestals, dashed line) from the original in the first rows of the ground
        a = np.asarray(f).copy()
        m = (o[240:246, :, :3].astype(int).sum(-1) > 560)
        a[240:246][m] = o[240:246][m]
        f = Image.fromarray(a, 'RGBA')
    if dressing:
        for i, x, fade in ((7, 300, 0.45), (3, 600, 0.45), (0, 268, 0.0), (5, 365, 0.0), (11, 420, 0.0), (12, 480, 0.0), (6, 545, 0.2)):
            put_feet(f, prop(i, fade, (21, 21, 21), 'props64v'), x, 240)
    for n, x in (('max_v2', 50), ('charlie_v3', 125), ('jade_v2a', 200)):
        put_feet(f, hero(n), x, 238)
    return f


# ---------------------------------------------------------------- sidescroller-tool sheets (candidate C, raw)
def ss_cells(name):
    im = Image.open(os.path.join(T, '_work/gen32', name + '.png')).convert('RGBA')
    return [im.crop((x, y, x + 32, y + 32)) for y in range(0, 128, 32) for x in range(0, 128, 32)]


def ss_tiles(name):
    cells = ss_cells(name)
    al = [np.asarray(c)[..., 3] > 0 for c in cells]
    fill = max(range(16), key=lambda i: al[i].mean())
    # top-edge tile: full-width, opaque in the lower half, open only above
    def top_score(m):
        if m[20:].mean() < 0.999 or m.mean() > 0.999:
            return -1
        rows = m.mean(axis=1)
        return float((rows > 0.99).sum()) - 5 * float(((rows > 0.01) & (rows < 0.99)).sum() > 4)
    ti = max(range(16), key=lambda i: top_score(al[i]))
    top = cells[ti]
    first = int(np.argmax(al[ti].mean(axis=1) > 0.5))
    t2 = Image.new('RGBA', (32, 32)); t2.alpha_composite(cells[fill], (0, 0)); t2.alpha_composite(top.crop((0, first, 32, 32)), (0, 0))
    return t2, cells[fill]


def ss_column(name, h):
    top, fill = ss_tiles(name)
    c = Image.new('RGBA', (32, h))
    c.alpha_composite(top, (0, 0))
    for y in range(32, h, 32):
        c.alpha_composite(fill, (0, y))
    return c


def stack(panels, out):
    """panels: [(label, image)] -> one sheet, each panel x2 with a caption bar."""
    W, H = 1280, 720
    s = Image.new('RGB', (W, len(panels) * (H + 28)), (30, 30, 34))
    d = ImageDraw.Draw(s)
    for i, (lab, im) in enumerate(panels):
        y = i * (H + 28)
        d.text((8, y + 8), lab, fill=(240, 240, 240))
        s.paste(im.convert('RGB').resize((W, H), Image.NEAREST), (0, y + 28))
    s.save(os.path.join(PREV, out))


if __name__ == '__main__':
    os.makedirs(PREV, exist_ok=True)
    note = ' (640x360 grid shown x2; PixelLab heroes pasted for scale)'
    b1, b2 = act1(), act2()
    names = {'candA_fs': 'A: PixelLab image_pro_from_style picks', 'candB_tp': 'B: PixelLab tiles_pro picks', 'candM_mix': 'M: recommended mix (cap slabs + plain brick + grass from tiles_pro, soil from from_style)'}
    for c, lab in names.items():
        stack([('BEFORE - procedural tiles at 2x2 blocks, Act I 27 s' + note, b1), ('AFTER - ' + lab, act1(c))], 'act1_before_after_%s.png' % c)
        stack([('BEFORE - procedural tiles at 2x2 blocks, Act II 76 s' + note, b2), ('AFTER - ' + lab + ' (colour tiles through the master grey grade)', act2(c))], 'act2_before_after_%s.png' % c)
    stack([('BEFORE - procedural, Act I', b1), ('AFTER - C: PixelLab sidescroller tileset tool, raw (SS32-A)', act1(ss='ssA'))], 'act1_before_after_candC_ss.png')
    stack([('BEFORE - procedural, Act II', b2), ('AFTER - C: PixelLab sidescroller tileset tool, raw (SS32-B) through the grey grade', act2(ss='ssB'))], 'act2_before_after_candC_ss.png')
    stack([('Act I - mix M tiles + PixelLab pencil props as set dressing', act1('candM_mix', True)),
           ('Act II - mix M tiles + PixelLab void props (graphite on black)', act2('candM_mix', True)),
           ('Act I - PROCEDURAL tiles + props only (dressing without re-tiling)', act1(None, True))], 'dressing_in_context.png')
    for n, im in (('act1_before', b1), ('act1_candA', act1('candA_fs')), ('act1_candB', act1('candB_tp')), ('act2_before', b2), ('act2_candA', act2('candA_fs')), ('act2_candB', act2('candB_tp')), ('act1_candM', act1('candM_mix')), ('act2_candM', act2('candM_mix'))):
        im.convert('RGB').save(os.path.join(PREV, n + '_640.png'))
    print('ok')
