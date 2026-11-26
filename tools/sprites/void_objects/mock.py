"""In-context mockups at 640x360 over frames of engine/out/review/full_v4.8.mp4 (_work/frames/f_<t>.png, 960x540).
Frame -> 320x180 (box) -> 640x360 (nearest); objects pasted 1:1 on the 640 grid, x zoom (nearest) in zoomed shots.
Old heroes are left in place (they are ~80 px on this grid, about the PixelLab heroes' 84 px).
Run: .venv/bin/python -I tools/sprites/void_objects/mock.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from common import *


def frame(t):
    f = Image.open(os.path.join(WORK, 'frames', 'f_%s.png' % t)).convert('RGB')
    return f.resize((320, 180), Image.BOX).resize((640, 360), Image.NEAREST).convert('RGBA')


def obj(n, zoom=1.0, fr=0):
    p = os.path.join(OUT, n + '.png')
    st = os.path.join(OUT, n + '_strip.png')
    im = Image.open(p).convert('RGBA')
    if fr and os.path.exists(st):
        s = Image.open(st).convert('RGBA'); im = s.crop((fr * im.width, 0, (fr + 1) * im.width, im.height))
    if zoom != 1:
        im = im.resize((round(im.width * zoom), round(im.height * zoom)), Image.NEAREST)
    return im


def put(f, im, x, y, anchor='tl'):
    if anchor == 'bc': x -= im.width // 2; y -= im.height
    f.alpha_composite(im, (int(x), int(y)))


SHOTS = {}


def shot(name, t):
    def deco(fn):
        SHOTS[name] = (t, fn); return fn
    return deco


@shot('45_page_sky', '45')
def s45(f):
    put(f, obj('terrain_slab3'), 508, 20)          # top right: the last slabs of the map, still hanging overhead
    put(f, obj('terrain_column'), 14, 258)         # bottom left: a column that came off with them
    put(f, obj('terrain_bits_b'), 296, 22)         # far debris


@shot('46_descent', '45.6')
def s46(f):
    put(f, obj('terrain_slab_missing'), 4, 60)     # a chunk that never finished loading ...
    put(f, obj('spinner', fr=2), 4 + 48 - 13, 60 - 34)   # ... spinner over the checker tile
    put(f, obj('terrain_ghost'), 540, 36)          # the last, almost erased trace of the map


@shot('55_huddle', '54.5')
def s55(f):
    put(f, obj('rubber_duck', 1.6), 592, 288, 'bc')   # "I just ask myself what it is that I need": the duck they ask


@shot('62_charlie', '62.4')
def s62(f):
    put(f, obj('brace_open_giant', 1.5), 2, 16)    # the unclosed { behind Charlie


@shot('66_jade_run_OPTION', '66')
def s66(f):
    put(f, obj('todo_sign', 1.5), 452, 218, 'bc')  # OPTIONAL: TODO stands where the ground is not built yet


@shot('76_gate_clean', '76')
def s76(f):
    pass                                           # nothing added: seam rule (camera right of x=-150 stays clean)


if __name__ == '__main__':
    pairs = []
    for name, (t, fn) in SHOTS.items():
        b = frame(t); a = b.copy(); fn(a)
        a.convert('RGB').save(os.path.join(PREV, 'void_in_context_%s.png' % name))
        pairs.append((b, a))
    sh = Image.new('RGB', (1280 + 12, len(pairs) * 364 + 4), (40, 40, 46))
    for i, (b, a) in enumerate(pairs):
        sh.paste(b.convert('RGB'), (4, 4 + i * 364)); sh.paste(a.convert('RGB'), (648, 4 + i * 364))
    sh.save(os.path.join(PREV, 'void_in_context_before_after.png'))
    print('ok')
