"""Cleanup of the 32 px PixelLab picks -> assets/sprites/pixellab/tiles_trial/{candA_fs,candB_tp}/ (0 gens, deterministic).
 - lock every pixel to the graphite/paper palette
 - remove the 1 px dark frame the from-style model draws (candA Act I tiles)
 - top surface at y=0 (grass shifted up; sky pixels above the blades transparent)
 - horizontal seam check (prints a seam score per tile: mean colour step across the wrap vs inside the tile)
 - colour versions of grass/dirt/brick by ramp mapping (existing engine colours) for the colour half / 3D causeway
 - Act I floor columns 32 x {120,168,180}, 3 variants
Usage: .venv/bin/python -I tools/sprites/tiles_trial/clean.py
"""
import os
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
T = os.path.join(ROOT, 'assets/sprites/pixellab/tiles_trial')
G = os.path.join(T, '_work/gen32')

PAL = ['#efe6d2', '#f7f0e0', '#e2d6bd', '#d6c9ae', '#2e2e33', '#4a4a50', '#6b6b72', '#9a9aa2', '#c4c4ca', '#dcdce0']
PALA = np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in PAL])
PAPER = {tuple(PALA[i]) for i in (0, 1, 2, 3)}
G0, G2, G3 = PALA[4], PALA[6], PALA[7]


def load(rel):
    return np.asarray(Image.open(os.path.join(G, rel)).convert('RGBA')).copy()


def lock(a):
    rgb = a[..., :3].astype(int)
    d = ((rgb[:, :, None, :] - PALA[None, None]) ** 2).sum(-1)
    a[..., :3] = PALA[d.argmin(-1)]
    return a


def luma(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def deframe(a, cap=False):
    """from-style Act I tiles carry a 1 px g0 frame: sides <- inner neighbour, bottom <- mortar grey, top kept on caps."""
    a = a.copy()
    a[:, 0] = a[:, 1]; a[:, 31] = a[:, 30]
    if not cap:
        a[0] = a[1]
    a[31, :, :3] = G3
    return a


def paper_lo(a):
    """floor fill one paper step darker (the engine's floorColumn fills with paperLo so the floor separates from the sky paper)."""
    a = a.copy()
    for src, dst in (('#e2d6bd', '#d6c9ae'), ('#efe6d2', '#e2d6bd'), ('#f7f0e0', '#efe6d2')):
        s_ = np.array([int(src[i:i + 2], 16) for i in (1, 3, 5)]); d_ = [int(dst[i:i + 2], 16) for i in (1, 3, 5)]
        m = (a[..., :3] == s_).all(-1)
        a[m, :3] = d_
    return a


def open_top_corners(a):
    """rounded cap slabs: paper pixels connected to the two top corners become transparent."""
    a = a.copy()
    paper = luma(a) > 205
    for sx in (0, 31):
        stack = [(0, sx)]
        seen = set()
        while stack:
            y, x = stack.pop()
            if (y, x) in seen or not (0 <= y < 8 and 0 <= x < 32) or abs(x - sx) > 7 or not paper[y, x]:
                continue
            seen.add((y, x)); a[y, x, 3] = 0
            stack += [(y + 1, x), (y, x + 1), (y, x - 1)]
    return a


def seam(a):
    f = a[..., :3].astype(float)
    wrap = np.abs(f[:, 0] - f[:, -1]).mean()
    inner = np.abs(f[:, 1:] - f[:, :-1]).mean()
    return wrap / max(inner, 1e-6)


def grass_top(a, sky_rows_keep=2):
    """shift the tile up so the first row with real pencil marks sits `sky_rows_keep` px below the tile top;
    paper pixels connected to the top become transparent (so it works on the black void as well as on paper)."""
    L = luma(a)
    dark = (L < 205).mean(axis=1)
    first = int(np.argmax(dark > 0.12))
    sh = max(0, first - sky_rows_keep)
    if sh:
        body = a[sh:]
        fill = a[32 - 2 * sh:32 - sh] if sh <= 12 else np.repeat(a[-1:], sh, 0)   # repeat the soil rows just above
        a = np.concatenate([body, fill], 0)
    # flood transparent from the top through paper pixels (column-wise, then 4-neighbour)
    L = luma(a)
    paper = L > 222
    sky = np.zeros(paper.shape, bool)
    sky[0] = paper[0]
    for y in range(1, 14):
        sky[y] = paper[y] & (sky[y - 1] | np.roll(sky[y - 1], 1) | np.roll(sky[y - 1], -1))
    a[sky, 3] = 0
    return a


def ramp_map(a, stops, mask=None):
    """map luminance through colour stops [(luma, '#hex'), ...] (nearest lower stop: stays hard-edged pixel art)."""
    out = a.copy()
    L = luma(a)
    cols = [np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)]) for _, c in stops]
    idx = np.zeros(L.shape, int)
    for k, (lv, _) in enumerate(stops):
        idx[L >= lv] = k
    rgb = np.array(cols)[idx]
    m = np.ones(L.shape, bool) if mask is None else mask
    out[..., :3][m] = rgb[m]
    return out


SOIL = [(0, '#2a160a'), (60, '#4a2a12'), (95, '#5a3418'), (140, '#6e4220'), (185, '#7c4a24'), (212, '#8a5428'), (236, '#a8703a')]
GRASS = [(0, '#14121c'), (60, '#1f5a1e'), (95, '#2f7a2a'), (140, '#3f9a36'), (185, '#4cae40'), (212, '#5cc04a'), (236, '#8ad870')]
BRICK = [(0, '#14121c'), (95, '#b85a20'), (150, '#b85a20'), (190, '#e88a3a'), (236, '#ffc27a')]


def colour_grass(a, band):
    """rows < band (per column: down to the first long run of soil) -> green ramp, rest -> soil ramp."""
    m = np.zeros(a.shape[:2], bool); m[:band] = True
    out = ramp_map(a, SOIL)
    out = ramp_map_into(out, a, GRASS, m)
    return out


def ramp_map_into(out, src, stops, mask):
    g = ramp_map(src, stops)
    out = out.copy(); out[mask] = g[mask]
    return out


def save(a, d, name):
    os.makedirs(d, exist_ok=True)
    Image.fromarray(a.astype(np.uint8), 'RGBA').save(os.path.join(d, name + '.png'))


def column(cap, bodies, h):
    rows = [cap]
    k = 0
    while sum(r.shape[0] for r in rows) < h:
        rows.append(bodies[k % len(bodies)]); k += 1
    return np.concatenate(rows, 0)[:h]


def build(name, src, opts):
    d = os.path.join(T, name)
    out = {}
    rep = []
    for key, rel in src.items():
        a = lock(load(rel))
        if key in opts.get('deframe', ()):
            a = deframe(a, cap=key.startswith('cap'))
        if key.startswith('grass'):
            a = grass_top(a, opts.get('sky', 2))
        if opts.get('floor_paper_lo') and (key.startswith('cap') or key.startswith('body')):
            a = paper_lo(a)
        if opts.get('open_corners') and key.startswith('cap'):
            a = open_top_corners(a)
        out[key] = a
        rep.append('%s seam=%.2f' % (key, seam(a)))
        save(a, d, key)
    # colour versions
    for key in list(out):
        if key.startswith('grass'):
            save(colour_grass(out[key], opts['band']), d, key + '_col')
        elif key.startswith('dirt'):
            save(ramp_map(out[key], SOIL), d, key + '_col')
        elif key == 'brick':
            save(ramp_map(out[key], BRICK), d, key + '_col')
    # Act I columns
    for v in range(3):
        bodies = [out['body%d' % v], out['body%d' % ((v + 1) % 3)], out['body%d' % v], out[opts['extra'][v]]]
        for h in (120, 168, 180):
            save(column(out['cap%d' % v], bodies, h), d, 'floor%d_%d' % (h, v))
    print(name, '|', '  '.join(rep))
    return out


CAND = {
    'candA_fs': (dict(cap0='fsA/c24.png', cap1='fsA/c25.png', cap2='fsA/c26.png',
                      body0='fsA/c0.png', body1='fsA/c1.png', body2='fsA/c2.png', bodyx0='fsA/c4.png', bodyx1='fsA/c13.png',
                      grass0='fsB/c0.png', grass1='fsB/c1.png', grass2='fsB/c2.png',
                      dirt0='fsB/c10.png', dirt1='fsB/c9.png', dirtx0='fsB/c17.png', brick='fsB/c25.png', fix0='fsB/c26.png', fix1='fsB/c24.png'),
                 dict(deframe=('cap0', 'cap1', 'cap2', 'body0', 'body1', 'body2', 'bodyx0', 'bodyx1'), band=9, sky=1,
                      extra=('body1', 'bodyx0', 'bodyx1'))),
    'candB_tp': (dict(cap0='tp/t0.png', cap1='tp/t1.png', cap2='tp/t2.png',
                      body0='tp/t3.png', body1='tp/t4.png', body2='tp/t5.png',
                      grass0='tp/t6.png', grass1='tp/t7.png', grass2='tp/t8.png',
                      dirt0='tp/t9.png', dirt1='tp/t10.png', brick='tp/t11.png', fix0='tp/t12.png', fix1='tp/t13.png', crate='tp/t14.png'),
                 dict(band=14, sky=2, extra=('body0', 'body1', 'body2'))),
    # recommended mix: chunky cap slabs + plain seamless brick (tiles_pro), grass tufts (tiles_pro) over hatched soil (from_style)
    'candM_mix': (dict(cap0='tp/t0.png', cap1='tp/t1.png', cap2='tp/t2.png',
                       body0='tp/t3.png', body1='tp/t3.png', body2='tp/t3.png', bodyx0='tp/t4.png', bodyx1='tp/t5.png',
                       grass0='tp/t6.png', grass1='tp/t7.png', grass2='tp/t8.png',
                       dirt0='fsB/c10.png', dirt1='fsB/c9.png', dirtx0='fsB/c17.png', brick='fsB/c25.png', fix0='fsB/c26.png', fix1='fsB/c24.png', crate='tp/t14.png'),
                  dict(band=14, sky=2, extra=('body0', 'bodyx0', 'bodyx1'), floor_paper_lo=True, open_corners=True)),
}

if __name__ == '__main__':
    for name, (src, opts) in CAND.items():
        build(name, src, opts)
