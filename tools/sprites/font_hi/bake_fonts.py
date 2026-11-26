#!/usr/bin/env python3
"""Bake 1-bit, hinted bitmap-font atlases for the 2x (640x360) type layer (half1_v3, unit core).

  .venv/bin/python tools/sprites/font_hi/bake_fonts.py

For each engine font key and density D this renders a vector font at (key size x D) px with FreeType's MONOCHROME hinted
rasteriser (stems snapped to whole pixels: a real pixel font at that size, no anti-alias thresholding) and writes
  engine/assets/fonts/hi/<key>@<D>.png   glyph atlas (white on transparent)
  engine/assets/fonts/hi/<key>@<D>.json  { size, ascent, descent, glyphs: { ch: [x, y, w, h, ox, oy, adv] } }
(ox, oy = bitmap offset from the pen position / line top, adv = advance, all in atlas texels.)
core/text.js draws from these under `--art2d pl`; a character missing from the atlas falls back to the old font scaled.
Charset: printable ASCII + punctuation + every non-ASCII character found in engine/src and analysis/*.json.
"""
import json, os, re, sys, glob
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
FD = os.path.join(ROOT, 'engine', 'assets', 'fonts'); OUT = os.path.join(FD, 'hi')
MED, BOLD = os.path.join(FD, 'NotoSansSC-Medium.otf'), os.path.join(FD, 'NotoSansSC-Bold.otf')
# key -> (font file, base size, densities)
JOBS = {'fp12': (MED, 12, [2, 4, 6, 8]), 'fp10': (BOLD, 10, [2, 4]), 'fp8': (BOLD, 8, [2, 4])}
# the 8 px display fonts keep their design and exact metrics: the native 1-bit glyphs are refined with Scale2x (EPX), which turns
# stair-steps into finer diagonals / rounded corners on the 2x grid (PixelLab create_font was tried and rejected: clogged counters)
EPX = {'px': (os.path.join(FD, 'PressStart2P-Regular.ttf'), 8, [2, 4]), 'sk': (os.path.join(FD, 'Silkscreen-Regular.ttf'), 8, [2]), 'skb': (os.path.join(FD, 'Silkscreen-Bold.ttf'), 8, [2])}

def epx(im):
    w, h = im.size; a = im.load(); out = Image.new('L', (w * 2, h * 2), 0); o = out.load()
    g = lambda x, y: a[x, y] if 0 <= x < w and 0 <= y < h else 0
    for y in range(h):
        for x in range(w):
            P, A, B, C, Dn = g(x, y), g(x, y - 1), g(x + 1, y), g(x - 1, y), g(x, y + 1)
            o[2 * x, 2 * y] = A if (C == A and C != Dn and A != B) else P
            o[2 * x + 1, 2 * y] = B if (A == B and A != C and B != Dn) else P
            o[2 * x, 2 * y + 1] = C if (Dn == C and Dn != B and C != A) else P
            o[2 * x + 1, 2 * y + 1] = Dn if (B == Dn and B != A and Dn != C) else P
    return out

def bake_epx(key, path, size, D, chars):
    f = ImageFont.truetype(path, size); asc, desc = f.getmetrics()
    from fontTools.ttLib import TTFont
    cmap = set(TTFont(path, lazy=True).getBestCmap().keys())
    glyphs = {}; cells = []
    for ch in chars:
        if ord(ch) not in cmap: continue
        adv = int(round(f.getlength(ch)))
        cell = Image.new('L', (adv + 4, size + 8), 0); d = ImageDraw.Draw(cell); d.fontmode = '1'
        d.text((2, 2), ch, font=f, fill=255)        # pen at x 2, line top at y 2
        k = 1
        while k < D: cell = epx(cell); k *= 2
        bb = cell.getbbox()
        if not bb: glyphs[ch] = [0, 0, 0, 0, 0, 0, adv * D]; continue
        cells.append((ch, cell.crop(bb), bb[0] - 2 * D, bb[1] - 2 * D, adv * D))
    W = 1024; x = y = 1; rowh = 0; pos = []
    for ch, im, ox, oy, adv in cells:
        if x + im.width + 1 > W: x = 1; y += rowh + 1; rowh = 0
        pos.append((x, y)); x += im.width + 1; rowh = max(rowh, im.height)
    atlas = Image.new('RGBA', (W, y + rowh + 1), (255, 255, 255, 0))
    for (ch, im, ox, oy, adv), (x, y) in zip(cells, pos):
        atlas.paste(Image.merge('RGBA', [Image.new('L', im.size, 255)] * 3 + [im]), (x, y)); glyphs[ch] = [x, y, im.width, im.height, ox, oy, adv]
    name = f'{key}@{D}'; atlas.save(os.path.join(OUT, name + '.png'), optimize=True)
    # emTop: rows are measured from PIL's line top; text.js subtracts (ascent - round(0.88 * size)); "top" overrides that
    json.dump({'key': key, 'dens': D, 'size': size * D, 'ascent': asc * D, 'descent': desc * D, 'top': 'pil', 'src': os.path.basename(path) + ' + Scale2x', 'glyphs': glyphs},
              open(os.path.join(OUT, name + '.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print(name, f'{len(glyphs)} glyphs', atlas.size)

def charset():
    cs = set(chr(c) for c in range(32, 127)) | set('→←↑↓…·—–‘’“”，。：；？！、（）《》％▮█▌■□▶◀●○★☆♪♫×÷±≠≤≥°…「」『』【】～')
    files = [f for pat in ('engine/src/**/*.js', 'analysis/**/*.json', 'analysis/*.json', 'engine/src/**/*.json') for f in glob.glob(os.path.join(ROOT, pat), recursive=True)]
    for f in files:
        try: s = open(f, encoding='utf8').read()
        except Exception: continue
        if f.endswith('.json'):
            try: s = json.dumps(json.load(open(f, encoding='utf8')), ensure_ascii=False)
            except Exception: pass
        cs |= set(ch for ch in s if ord(ch) > 126 and ch.isprintable() and ord(ch) < 0x10000)
    return sorted(cs)

def bake(key, path, size, D, chars):
    px = size * D; f = ImageFont.truetype(path, px); asc, desc = f.getmetrics()
    cmap = set()
    try:
        from fontTools.ttLib import TTFont
        cmap = set(TTFont(path, lazy=True).getBestCmap().keys())
    except Exception: cmap = None
    glyphs = {}; cells = []
    for ch in chars:
        if cmap is not None and ord(ch) not in cmap: continue
        adv = int(round(f.getlength(ch)))
        mask = f.getmask(ch, mode='1'); w, h = mask.size
        bb = f.getbbox(ch)  # (x0, y0, x1, y1) relative to the pen / line top
        if w == 0 or h == 0: glyphs[ch] = [0, 0, 0, 0, 0, 0, adv]; continue
        im = Image.frombytes('L', (w, h), bytes(mask)).point(lambda v: 255 if v else 0)
        cells.append((ch, im, bb[0], bb[1], adv))
    W = 1024 if px <= 24 else 2048 if px <= 48 else 4096; x = y = 1; rowh = 0
    pos = []
    for ch, im, ox, oy, adv in cells:
        if x + im.width + 1 > W: x = 1; y += rowh + 1; rowh = 0
        pos.append((x, y)); x += im.width + 1; rowh = max(rowh, im.height)
    H = y + rowh + 1; atlas = Image.new('RGBA', (W, H), (255, 255, 255, 0))
    for (ch, im, ox, oy, adv), (x, y) in zip(cells, pos):
        atlas.paste(Image.merge('RGBA', [Image.new('L', im.size, 255)] * 3 + [im]), (x, y))
        glyphs[ch] = [x, y, im.width, im.height, ox, oy, adv]
    name = f'{key}@{D}'
    atlas.save(os.path.join(OUT, name + '.png'), optimize=True)
    json.dump({'key': key, 'dens': D, 'size': px, 'ascent': asc, 'descent': desc, 'src': os.path.basename(path), 'glyphs': glyphs},
              open(os.path.join(OUT, name + '.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print(name, f'{len(glyphs)} glyphs', atlas.size)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); chars = charset(); print(len(chars), 'chars')
    for key, (path, size, ds) in JOBS.items():
        for D in ds: bake(key, path, size, D, chars)
    for key, (path, size, ds) in EPX.items():
        for D in ds: bake_epx(key, path, size, D, chars)
    json.dump({'fonts': sorted(f[:-5] for f in os.listdir(OUT) if f.endswith('.json') and f != 'index.json')}, open(os.path.join(OUT, 'index.json'), 'w'))
