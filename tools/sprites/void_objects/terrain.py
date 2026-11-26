"""Family A: leftover / unloaded Act I map pieces, composited from tiles_trial/candM_mix (0 generations).
Treatment: luma -> dim graphite ramp, brick-course ragged breaks, Eraser swipes (alpha holes + faint smear + crumbs).
Run: .venv/bin/python -I tools/sprites/void_objects/terrain.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
from common import *

T = 32
tile = lambda n: Image.open(os.path.join(TILES, n + '.png')).convert('RGBA')


def compose(rows):
    """rows: list of rows of tile names ('' = empty)."""
    w = max(len(r) for r in rows)
    im = Image.new('RGBA', (w * T, len(rows) * T), (0, 0, 0, 0))
    for j, r in enumerate(rows):
        for i, n in enumerate(r):
            if n:
                im.alpha_composite(tile(n), (i * T, j * T))
    return im


def ragged(im, rng, sides='b', depth=14, y0=0):
    """Break edges along brick courses: knock out 8x8 half-brick cells with probability rising toward the edge."""
    a = np.asarray(im).copy()
    h, w = a.shape[:2]
    for cy in range(y0, h, 8):
        off = 0 if (cy // 8) % 2 == 0 else -4
        for cx in range(off, w, 8):
            d = 1e9
            if 'b' in sides: d = min(d, h - (cy + 8))
            if 'l' in sides: d = min(d, cx)
            if 'r' in sides: d = min(d, w - (cx + 8))
            if 't' in sides: d = min(d, cy - y0)
            p = max(0.0, 1 - d / depth) ** 1.3
            if rng.random() < p:
                a[max(0, cy):cy + 8, max(0, cx):cx + 8, 3] = 0
    return Image.fromarray(a, 'RGBA')


def erase(im, rng, swipes, smear=0.10, crumbs=6):
    """Eraser swipes: (x0, y0, x1, y1, width) capsules. Inside: alpha -> 0 except a sparse dark smear; crumbs fall below."""
    m = Image.new('L', im.size, 0)
    d = ImageDraw.Draw(m)
    for (x0, y0, x1, y1, wd) in swipes:
        d.line((x0, y0, x1, y1), fill=255, width=wd)
        for (x, y) in ((x0, y0), (x1, y1)):
            d.ellipse((x - wd / 2, y - wd / 2, x + wd / 2, y + wd / 2), fill=255)
    m = np.asarray(m) > 0
    # ragged swipe edge: 2 px streak dither along the stroke direction (diagonal)
    yy, xx = np.mgrid[0:im.height, 0:im.width]
    edge = m & ~(np.roll(m, 2, 0) & np.roll(m, -2, 0) & np.roll(m, 2, 1) & np.roll(m, -2, 1))
    keep_edge = edge & (((xx + yy) % 3) == 0)
    a = np.asarray(im).copy()
    had = a[..., 3] > 0
    sm = m & had & (rng.random(m.shape) < smear) & (((xx - yy) % 2) == 0)
    hole = m & ~keep_edge
    a[hole, 3] = 0
    a[sm] = rgb(G[2]) + (255,)                      # graphite ghost left in the rubbed area
    out = Image.fromarray(a, 'RGBA')
    return out


def crumbs(im, rng, n=7, spread=10):
    """Eraser rubbings: a few 1-2 px specks hanging under / beside the piece (canvas grows)."""
    c = Image.new('RGBA', (im.width + 8, im.height + spread), (0, 0, 0, 0))
    c.alpha_composite(im, (4, 0))
    a = np.asarray(c).copy()
    al = a[..., 3] > 0
    cols = np.where(al.any(0))[0]
    for _ in range(n):
        x = int(rng.choice(cols)) + int(rng.integers(-3, 4))
        x = min(max(x, 0), c.width - 2)
        ys = np.where(al[:, min(max(x, 0), c.width - 1)])[0]
        yb = (ys.max() if len(ys) else im.height - 8) + int(rng.integers(2, spread - 1))
        yb = min(yb, c.height - 1)
        a[yb, x] = rgb(G[int(rng.integers(3, 6))]) + (255,)
        if rng.random() < 0.4:
            a[yb, x + 1] = rgb(G[3]) + (255,)
    return Image.fromarray(a, 'RGBA')


def ghost(im):
    """Almost fully erased: only the darkest pencil lines survive, as a faint trace."""
    a = np.asarray(im).astype(np.float32)
    L = luma(a)
    line = (L < 150) & (a[..., 3] > 127)
    out = np.zeros(a.shape, dtype=np.uint8)
    out[line] = rgb(G[2]) + (255,)
    yy, xx = np.mgrid[0:im.height, 0:im.width]
    out[line & (((xx * 3 + yy * 5) % 7) < 2), 3] = 0     # broken line
    return Image.fromarray(out, 'RGBA')


def finish(im, rng, hi=5, n_crumbs=6):
    g = to_graphite(im, lo=0, hi=hi, gamma=1.25, src_lo=60, src_hi=235)
    # keep rubbed-smear pixels at their set tone, then crumbs
    return trim(crumbs(g, rng, n_crumbs))


def build():
    out = {}
    r = np.random.default_rng(41)
    # 1. one loose cap slab, a corner rubbed out
    im = compose([['cap0']])
    im = erase(im, r, [(22, -4, 40, 14, 12)])
    out['terrain_tile'] = finish(im, r, n_crumbs=4)
    # 2. three cap slabs with a ragged course of brick hanging under; right end half-erased
    im = compose([['cap1', 'cap0', 'cap2'], ['body0', 'body1', 'body0']])
    im = ragged(im, r, 'blr', depth=20, y0=32)
    im = erase(im, r, [(70, -6, 100, 40, 14), (84, 30, 100, 66, 10)])
    out['terrain_slab3'] = finish(im, r)
    # 3. broken column: cap + two brick rows, bottom crumbled, one swipe through the middle
    im = compose([['cap2'], ['bodyx0'], ['body0']])
    im = ragged(im, r, 'b', depth=26, y0=32)
    im = erase(im, r, [(-6, 60, 38, 44, 9)])
    out['terrain_column'] = finish(im, r)
    # 4. brick fragment: inside-of-the-wall, no cap, ragged all round
    im = compose([['body1', 'body0'], ['body0', 'bodyx1']])
    im = ragged(im, r, 'blr', depth=16, y0=0)
    im = erase(im, r, [(-4, -2, 30, 14, 12)])
    out['terrain_brick'] = finish(im, r, hi=4, n_crumbs=5)
    # 5. step: two columns of different heights (a corner of the level)
    im = compose([['', 'cap0'], ['cap1', 'body0'], ['body1', 'body2']])
    im = ragged(im, r, 'b', depth=22, y0=64)
    im = erase(im, r, [(-8, 30, 26, 56, 11)])
    out['terrain_step'] = finish(im, r)
    # 6. ghost: a 3-slab run that the Eraser got almost all of -- only a pencil trace + one surviving half tile
    base = compose([['cap0', 'cap1', 'cap2']])
    gh = ghost(base)
    keep = to_graphite(base, 0, 6, 1.25, 60, 235).crop((0, 0, 18, 32))
    keep = erase(keep, r, [(16, -4, 22, 36, 8)])
    gh.paste(keep, (0, 0), keep)
    out['terrain_ghost'] = trim(crumbs(gh, r, 8))
    # 6b. slab run whose middle tile never loaded: missing-texture checker tile in the gap (spinner goes above it in the scene)
    im = compose([['cap0', '', 'cap2'], ['body0', 'body1', 'body0']])
    im = ragged(im, r, 'blr', depth=18, y0=32)
    g = to_graphite(im, 0, 5, 1.25, 60, 235)
    mt = os.path.join(WORK, 'proc', 'missing_texture.png')
    if os.path.exists(mt):
        g.alpha_composite(Image.open(mt).convert('RGBA'), (32, 0))
    out['terrain_slab_missing'] = trim(crumbs(g, r, 6))
    # 7. far parallax debris: small dim bits (single bricks / half slab), for the deep background
    im = compose([['body0']]).crop((0, 8, 24, 24))
    im = ragged(im, r, 'lr', depth=8)
    out['terrain_bits_a'] = trim(to_graphite(im, 0, 4, 1.25, 60, 235))
    im = compose([['cap1']]).crop((0, 0, 32, 16))
    im = erase(im, r, [(20, -4, 34, 20, 9)])
    out['terrain_bits_b'] = trim(to_graphite(im, 0, 4, 1.25, 60, 235))
    for k, v in out.items():
        v.save(os.path.join(OUT, k + '.png'))
        print(k, v.size)
    # preview x4
    W = sum(v.width for v in out.values()) + 12 * (len(out) + 1)
    H = max(v.height for v in out.values()) + 24
    sh = Image.new('RGBA', (W, H), VOID + (255,))
    x = 12
    for v in out.values():
        sh.alpha_composite(v, (x, H - 12 - v.height)); x += v.width + 12
    sh.resize((W * 3, H * 3), Image.NEAREST).save(os.path.join(WORK, 'terrain_x3.png'))


if __name__ == '__main__':
    build()
