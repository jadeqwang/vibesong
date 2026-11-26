#!/usr/bin/env python3
"""models r8: face states for a grafted head from PixelLab edits of its front grid (genface_front.py).

Each edit (work/gs/<src>_<state>.png, PixelLab edit_image_pro_flash with palette correction on <src>_front.png) is diffed
against the front grid inside the layer's row band; changed cells -> [j, k, material] in the head-space lattice. Writes
engine/src/core/heromodels/faces/genstates_<tag>.js (facegen.js genFaceRig / genResolve).
  genface_states.py <tag> [--src <tag whose edits to use>]
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[2]
W = ROOT / 'engine/out/review/chars3d_r7/face_r8/work'
OUT = ROOT / 'engine/src/core/heromodels/faces'
BANDS = {'brows': (19, 28), 'eyes': (28, 43), 'mouth': (44, 59)}    # PNG rows (front grid, 64 px)
COLS = {'brows': (12, 52), 'eyes': (10, 54), 'mouth': (18, 46)}     # PNG columns (the face, not the side hair)
LAYERS = {   # layer -> state -> edit file suffix
    'brows': {'neutral': None, 'raised': 'surprised'},
    'eyes': {'open': None, 'closed': 'blink', 'half': 'half', 'happy': 'laugh', 'wide': 'surprised'},
    'mouth': {'rest': None, 'smile': 'smile', 'laugh': 'laugh', 'A': 'A', 'O': 'O', 'E': 'E', 'o': 'surprised'},
}
EMOTES = {
    'neutral': ('neutral', 'open', 'rest'), 'smile': ('neutral', 'open', 'smile'), 'laugh': ('neutral', 'happy', 'laugh'),
    'sing_soft': ('neutral', 'closed', 'O'), 'sing': ('neutral', 'open', 'A'), 'shout': ('raised', 'wide', 'A'),
    'surprised': ('raised', 'wide', 'o'), 'determined': ('neutral', 'half', 'rest'), 'blink': ('neutral', 'closed', 'rest'),
}
VISEMES = {'rest': 'rest', 'A': 'A', 'E': 'E', 'O': 'O', 'U': 'O', 'M': 'rest', 'F': 'E'}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('tag'); ap.add_argument('--src'); ap.add_argument('--white', action='store_true', help='r8b: eye-layer sclera cells -> the graft white entry'); ap.add_argument('--bands', default='', help='r8e (Charlie): PNG row bands brows0,brows1,eyes0,eyes1,mouth0,mouth1 (default = BANDS; his mouth sits higher on the grid)'); a = ap.parse_args(); src = a.src or a.tag
    G = json.load(open(W / 'gs' / f'{a.tag}_front.json'))
    pal = np.load(W / f'graft_{a.tag}.npz')['pal'].astype(int)
    base = np.array(Image.open(W / 'gs' / (f'{src}_front_pre.png' if (W / 'gs' / f'{src}_front_pre.png').exists() else f'{src}_front.png')).convert('RGBA')).astype(int)   # the diff is taken against the edited source; colours snap to <tag>'s palette
    extra = {}
    # the graft's cute skin pass changed the skin colours after the edits were made on the old front: re-apply it to the edits
    import sys; sys.path.insert(0, str(Path(__file__).parent)); from graft_head import oklab, lab2srgb, is_skin
    old = np.array(Image.open(W / 'gs' / f'{src}_front_pre.png').convert('RGBA')).astype(int) if (W / 'gs' / f'{src}_front_pre.png').exists() else None
    if old is not None:
        sk = (old[..., 3] > 128) & is_skin(old[..., :3]); med = np.median(oklab(old[..., :3][sk]), 0)
        sbase = oklab(np.array([[0xf6, 0xcd, 0xb0]]))[0]
        def cute(c):
            if not is_skin(np.array(c[:3])[None])[0]: return c
            L = oklab(np.array(c[:3])[None])[0]
            if np.sqrt(((L - med) ** 2).sum()) >= 0.09: return c
            return np.concatenate([lab2srgb((L + 0.65 * (sbase - L))[None])[0], c[3:]])
    else:
        cute = lambda c: c
    gm = json.load(open(W / f'graft_{a.tag}.json')); wq = None
    if a.white and gm.get('white'):
        wc = np.array([int(gm['white'][i:i + 2], 16) for i in (1, 3, 5)]); wq = int(((pal - wc) ** 2).sum(1).argmin())
    def mat_of(c, L=None):
        if wq is not None and L == 'eyes':   # r8b: a light neutral / cool cell in an eye state = eye white -> the fixed white
            o = oklab(np.array(c[:3])[None])[0]
            if o[0] > 0.6 and abs(o[1]) < 0.025 and o[2] < 0.015: return f'g{a.tag}_{wq}'
        d = ((pal - c[:3]) ** 2).sum(1); q = int(d.argmin())
        if d[q] <= 48: return f'g{a.tag}_{q}'
        hx = '#%02x%02x%02x' % tuple(c[:3]); nm = f'g{a.tag}_x{len(extra)}' if hx not in extra.values() else [k for k, v in extra.items() if v == hx][0]
        extra[nm] = hx; return nm
    layers = {}; stats = {}
    for L, states in LAYERS.items():
        layers[L] = {}
        r0, r1 = BANDS[L] if not a.bands else [int(v) for v in a.bands.split(',')][2 * ['brows', 'eyes', 'mouth'].index(L):][:2]
        for st, suf in states.items():
            cells = []
            if suf:
                im = np.array(Image.open(W / 'gs' / f'{src}_{suf}.png').convert('RGBA')).astype(int)
                for py in range(r0, r1):
                    for px in range(*COLS[L]):
                        if base[py, px, 3] < 128 or im[py, px, 3] < 128: continue
                        if np.abs(im[py, px, :3] - base[py, px, :3]).sum() < 12: continue
                        if is_skin(im[py, px, :3][None])[0] and is_skin(base[py, px, :3][None])[0] and np.sqrt(((oklab(im[py, px, :3][None]) - oklab(base[py, px, :3][None])) ** 2).sum()) < 0.06: continue   # a skin tone drift of the edit, not a change
                        cells.append([G['J1'] - (py - G['OY']), G['K1'] - (px - G['OX']), mat_of(cute(im[py, px]), L)])
            layers[L][st] = cells; stats[f'{L}.{st}'] = len(cells)
    js = [c[0] for L in layers.values() for s in L.values() for c in s] or [200]
    ks = [c[1] for L in layers.values() for s in L.values() for c in s] or [0]
    data = dict(tag=a.tag, src=src, box=[min(js), max(js), min(ks), max(ks)], layers=layers,
                emotes={e: dict(brows=b, eyes=ey, mouth=m) for e, (b, ey, m) in EMOTES.items()}, visemes=VISEMES, extraPalette=extra)
    (OUT / f'genstates_{a.tag}.js').write_text('// generated by tools/sprites/genface_states.py (models r8): face states of a grafted head, cells [j, k, material] in head space\nexport default ' + json.dumps(data) + ';\n')
    print(json.dumps(stats), 'extra', extra, 'box', data['box'])


if __name__ == '__main__':
    main()
