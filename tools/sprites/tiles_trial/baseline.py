"""Python port of the engine's procedural terrain tiles (read-only reference; engine untouched).
Sources: engine/src/scenes/act1/common.js floorColumn, engine/src/scenes/act2/art.js fixture/grass/dirt/brick.
Usage: .venv/bin/python tools/sprites/tiles_trial/baseline.py  -> assets/sprites/pixellab/tiles_trial/_work/baseline/*.png
"""
import os
from PIL import Image

ROOT = os.path.join(os.path.dirname(__file__), '..', '..', '..')
OUT = os.path.join(ROOT, 'assets/sprites/pixellab/tiles_trial/_work/baseline')
PAL = dict(paper='#efe6d2', paperHi='#f7f0e0', paperLo='#e2d6bd', paperSpeck='#d6c9ae',
           g0='#2e2e33', g1='#4a4a50', g2='#6b6b72', g3='#9a9aa2', g4='#c4c4ca', g5='#dcdce0')
OUTL = '#14121c'


def hexrgb(c):
    c = c.lstrip('#')
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def canvas(w, h):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))

    def px(x, y, c, ww=1, hh=1):
        col = hexrgb(c)
        for yy in range(max(0, y), min(h, y + hh)):
            for xx in range(max(0, x), min(w, x + ww)):
                im.putpixel((xx, yy), col)
    return im, px


def imul(a, b):
    return ((a & 0xffffffff) * (b & 0xffffffff)) & 0xffffffff


def mulberry32(seed):
    st = [seed & 0xffffffff]

    def r():
        st[0] = (st[0] + 0x6D2B79F5) & 0xffffffff
        t = st[0]
        t = imul(t ^ (t >> 15), t | 1)
        t ^= (t + imul(t ^ (t >> 7), t | 61)) & 0xffffffff
        t &= 0xffffffff
        return ((t ^ (t >> 14)) & 0xffffffff) / 4294967296
    return r


def floor_column(h=60, variant=0):
    im, px = canvas(16, h)
    px(0, 0, PAL['paperLo'], 16, h)
    px(0, 0, PAL['g0'], 16, 10); px(1, 1, PAL['g4'], 14, 8); px(1, 1, PAL['g5'], 14, 2)
    for i in range(6):
        px(3 + i * 2, 4 + (i % 2), PAL['g3'], 1, 3)
    px(15, 0, PAL['g1'], 1, 10)
    y = 10
    while y < h:
        off = 8 if ((y - 10) // 8) % 2 else 0
        px(0, y, PAL['g2'], 16, 1)
        px((off + 15 + variant * 3) % 16, y + 1, PAL['g2'], 1, 7)
        for k in range(4):
            px((off + 3 + k * 3 + variant) % 16, y + 3 + (k % 3), PAL['g4'], 1, 2)
        y += 8
    return im


def fixture_tile(v=0):
    im, px = canvas(16, 16)
    px(0, 0, PAL['g1'], 16, 16); px(1, 1, PAL['g4'], 14, 14); px(1, 1, PAL['g5'], 14, 1); px(1, 1, PAL['g5'], 1, 14)
    px(14, 2, PAL['g3'], 1, 13); px(2, 14, PAL['g3'], 12, 1)
    for i in range(6):
        px(3 + i * 2 + (v % 2), 4 + (i % 3), PAL['g3'], 1, 4)
    return im


def grass_tile(v=0):
    r = mulberry32(v + 3)
    im, px = canvas(16, 16)
    px(0, 0, '#5a3418', 16, 16); px(0, 5, '#8a5428', 16, 11); px(0, 15, '#5a3418', 16, 1)
    for i in range(6):
        x = int(r() * 14) + 1; y = 7 + int(r() * 7)
        px(x, y, '#a8703a' if i % 2 else '#6e4220', 2, 1)
    px(0, 0, '#2f7a2a', 16, 5); px(0, 0, '#5cc04a', 16, 2); px(0, 2, '#3f9a36', 16, 1)
    for x in range(0, 16, 3):
        px(x + (v % 2), 5, '#2f7a2a', 1, 1 + ((x + v) % 2))
    px(0, 0, OUTL, 16, 1)
    return im


def dirt_tile(v=0):
    r = mulberry32(v + 11)
    im, px = canvas(16, 16)
    px(0, 0, '#8a5428', 16, 16)
    for i in range(7):
        x = int(r() * 14) + 1; y = int(r() * 14) + 1
        px(x, y, '#a8703a' if i % 2 else '#6e4220', 2, 1)
    return im


def brick_tile(v=0):
    im, px = canvas(16, 16)
    px(0, 0, OUTL, 16, 16); px(1, 1, '#e88a3a', 14, 14); px(1, 1, '#ffc27a', 14, 2); px(1, 7, '#b85a20', 14, 1)
    px(8, 1, '#b85a20', 1, 6); px(4, 8, '#b85a20', 1, 7); px(12, 8, '#b85a20', 1, 7)
    return im


def all_tiles():
    t = {}
    for v in range(3):
        t['floor60_%d' % v] = floor_column(60, v)
        t['grass%d' % v] = grass_tile(v)
    for v in range(2):
        t['dirt%d' % v] = dirt_tile(v)
        t['fix%d' % v] = fixture_tile(v)
    t['brick'] = brick_tile()
    return t


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    T = all_tiles()
    for k, im in T.items():
        im.save(os.path.join(OUT, k + '.png'))
    # sheet: x8, on paper
    sheet = Image.new('RGBA', (16 * 12 + 13 * 4, 60 + 8), hexrgb(PAL['paper']))
    x = 4
    for k in ['floor60_0', 'floor60_1', 'floor60_2', 'grass0', 'grass1', 'grass2', 'dirt0', 'dirt1', 'brick', 'fix0', 'fix1']:
        sheet.paste(T[k], (x, 4)); x += 20
    sheet = sheet.resize((sheet.width * 8, sheet.height * 8), Image.NEAREST)
    sheet.save(os.path.join(OUT, '..', '..', 'previews', 'baseline_tiles_x8.png'))
    print('ok', len(T))
