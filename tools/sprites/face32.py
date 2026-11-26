#!/usr/bin/env python3
"""face32: 2D voxel-look preview of a hero's 32x44 face grid (engine/src/core/heromodels/faces/<name>32.js).

The data file is `export default { ...plain JSON... }`: palette, legend, and per design a static layer plus three state
layers (brows / eyes / mouth), each state a small ASCII block at an anchor ('.' = leave as is). This tool composes a state,
draws it in head context (hair, bun, pencil caps, neck, collar hint) as jittered, edge-ringed voxels, and writes review
sheets at design size and at true screen sizes (face 200 px and 60 px wide).

  .venv/bin/python tools/sprites/face32.py sheets                 # every sheet -> engine/out/review/chars3d_r7/face/
  .venv/bin/python tools/sprites/face32.py sheets --only emotes   # one sheet (candidates|emotes|states|lipsync|blink|look|before_after|shape)
  .venv/bin/python tools/sprites/face32.py sheets --design B --only emotes,lipsync   # per-design sheets for another candidate -> <sheet>_B.png
  .venv/bin/python tools/sprites/face32.py tile --design C --emote laugh --px 16 -o /tmp/x.png   # [--crop head|face|eyes|mouth] [--face-px 200]
  .venv/bin/python tools/sprites/face32.py tile --brows furrowed --eyes open --mouth A --look 1,0 --blink 0.5 -o /tmp/x.png
  .venv/bin/python tools/sprites/face32.py lint                   # row widths, legend, palette size, mirror check
  .venv/bin/python tools/sprites/face32.py set designs.A.mouth.states.rest <<'EOF'   # replace one block's rows from stdin
  ...rows...
  EOF
"""
import argparse, json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'engine/src/core/heromodels/faces/jade32.js'
OUT = ROOT / 'engine/out/review/chars3d_r7/face'
REFS = ROOT / 'engine/out/review/chars3d_r7/refs'
PAPER = ROOT / 'assets/sheets/v11/paper_expr_jade_v11.png'
SPRITE = ROOT / 'assets/sprites/pixellab/jade_v3_hi/Idle/rotations/south.png'
BG = '#dccfbf'
# head-context materials (preview only; the engine's own palette owns these)
CTX = {'hair': '#33262a', 'hairHi': '#4f3d42', 'hairLo': '#231a1d', 'neck': '#dcae92', 'top': '#1d1d23', 'jacket': '#f4f2ee',
       'jacketRib': '#d6d3cc', 'orange': '#f27a22', 'hpCup': '#2a2a30', 'pencil': '#f0c63a', 'ferrule': '#b4b8c2',
       'capPink': '#f08fa2', 'capBlue': '#2f62dc'}
X0, X1, Y0, Y1 = -8, 40, -30, 56          # canvas in voxel cells (col, row) around the 32x44 grid
FACE_VOX = 35                              # cheek width in voxels (wCheek 7.0 * 2 / 0.4): the 'face width' of the screen sizes


# ------------------------------------------------------------------------------------------------ data
def load(path=DATA):
    txt = Path(path).read_text()
    return json.loads(txt[txt.index('{'):].rstrip().rstrip(';'))


def _dumps(o, ind=0):
    sp = ' ' * ind
    num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
    simple = lambda v: not isinstance(v, (dict, list)) or (isinstance(v, list) and all(num(x) for x in v))
    if isinstance(o, dict):
        if not o:
            return '{}'
        if all(simple(v) for v in o.values()):
            s = '{' + ', '.join(f'{json.dumps(k)}: {json.dumps(v)}' for k, v in o.items()) + '}'
            if len(s) + ind <= 140:
                return s
        return '{\n' + ',\n'.join(f'{sp} {json.dumps(k)}: {_dumps(v, ind + 1)}' for k, v in o.items()) + '\n' + sp + '}'
    if isinstance(o, list):
        if not any(isinstance(x, (str, dict)) for x in o) and len(json.dumps(o)) < 80:
            return json.dumps(o)
        return '[\n' + ',\n'.join(f'{sp} {_dumps(x, ind + 1)}' for x in o) + ']'
    return json.dumps(o)


def save(F, path=DATA):
    Path(path).write_text('export default ' + _dumps(F) + '\n')


def hexrgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], dtype=np.float64)


# ------------------------------------------------------------------------------------------------ compose
def resolve(F, dname, sel):
    """sel: {emote?, brows?, eyes?, mouth?, look?, blink?, viseme?} -> concrete {brows, eyes, mouth, look}"""
    D = F['designs'][dname]
    s = dict(F['emotes'][sel['emote']]) if sel.get('emote') else {}
    for k in ('brows', 'eyes', 'mouth', 'look'):
        if sel.get(k) is not None:
            s[k] = sel[k]
    s.setdefault('brows', 'neutral'); s.setdefault('eyes', 'open'); s.setdefault('mouth', 'rest'); s.setdefault('look', [0, 0])
    vis = sel.get('viseme')
    if vis and vis != 'rest':                                   # a lip-sync viseme replaces the emote's mouth; 'rest' keeps it
        s['mouth'] = F.get('visemes', {}).get(vis, vis)
    b = sel.get('blink') or 0
    E = D['eyes']
    if b > 0 and E['states'][s['eyes']].get('iris'):            # blink only closes eyes that are open
        for thr, name in E.get('blink', [[0.3, 'half'], [0.75, 'closed']]):
            if b >= thr:
                s['eyes'] = name
    return s


def compose(F, dname, sel):
    """-> rows x cols list of material names (None = untouched skin)"""
    D = F['designs'][dname]; R, C = F['grid']['rows'], F['grid']['cols']; leg = F['legend']
    s = resolve(F, dname, sel)
    g = [[None] * C for _ in range(R)]

    def put(r, c, ch):
        if ch != '.' and 0 <= r < R and 0 <= c < C:
            g[r][c] = leg[ch]

    def block(anchor, rows):
        for dr, row in enumerate(rows):
            for dc, ch in enumerate(row):
                put(anchor[0] + dr, anchor[1] + dc, ch)

    for b in D.get('static', []):
        block(b['anchor'], b['rows'])
    block(D['brows']['anchor'], D['brows']['states'][s['brows']])
    E = D['eyes']; st = E['states'][s['eyes']]; rows = st['rows']; a = E['anchor']; W = len(rows[0]); ap = set(E.get('aperture', 'we'))
    L = E.get('look', {'dx': 2, 'dy': 1}); lk = [max(-1, min(1, v)) for v in s['look']]
    dc_, dr_ = -round(lk[0] * L['dx']), -round(lk[1] * L['dy'])   # look[0] > 0 = the hero's right (+z) = image-left; look[1] > 0 = up
    for mirror in (False, True):
        cells = {}
        for r_, row in enumerate(rows):
            for c_, ch in enumerate(row):
                if ch != '.':
                    cells[(r_, W - 1 - c_ if mirror else c_)] = ch
        oc = C - a[1] - W if mirror else a[1]
        if st.get('iris'):
            I = E['iris'][st['iris']]; iw = len(I['rows'][0]); ar, ac = I['at']
            if mirror:
                ac = W - ac - iw
            vis = {}
            for r_, row in enumerate(I['rows']):
                row = row[::-1] if mirror else row
                for c_, ch in enumerate(row):
                    key = (ar + r_ + dr_, ac + c_ + dc_)
                    if ch != '.' and cells.get(key) in ap:
                        vis[key] = ch
            if I.get('glint') and vis:                           # the catchlight rides with the iris (never mirrored); if the lid
                gk = (ar + I['glint'][0] + dr_, ac + I['glint'][1] + dc_)   # or the eye corner hides it, it moves to the nearest visible iris cell
                if gk not in vis:
                    gk = min(vis, key=lambda k: (abs(k[0] - gk[0]) + abs(k[1] - gk[1]), k[0], k[1]))
                vis[gk] = 'g'
            cells.update(vis)
        for (r_, c_), ch in cells.items():
            put(a[0] + r_, oc + c_, ch)
    block(D['mouth']['anchor'], D['mouth']['states'][s['mouth']])
    return g


# ------------------------------------------------------------------------------------------------ head context scene
def _h(r, c, k=0):
    n = (r * 73856093) ^ (c * 19349663) ^ (k * 83492791)
    n = (n ^ (n >> 13)) * 1274126177 & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.0


def scene(F, grid, D=None):
    """-> (mats[row][col] over the canvas (None = background), ao[row][col])"""
    S = F['shape']; G = F['grid']; vox = G['voxel']; R, C = G['rows'], G['cols']
    if D and D.get('shape'):
        S = {**S, **D['shape']}
    hl, ch = S['hairline'], S['chin']
    def w(y):
        d = y - ch['yChin']
        if d < 0: return -1
        if d < ch['h']:
            u = d / ch['h']; return ch['w'] * math.sqrt(u * (2 - u))
        return min(ch['wCheek'], ch['w'] + ch['k'] * (d - ch['h']))
    def hairline(z):
        return hl['y0'] - hl['k'] * abs(z) ** hl.get('p', 2)
    H, Wd = Y1 - Y0, X1 - X0
    M = [[None] * Wd for _ in range(H)]
    bun = (0.0, -10.0, 8.6)                                     # u, v, radius (voxels)
    for ri in range(H):
        r = Y0 + ri; v = r + 0.5; y = G['yTop'] - v * vox
        for ci in range(Wd):
            c = X0 + ci; u = c - (C / 2 - 0.5); z = -u * vox; au = abs(u)
            m = None
            # pencils through the bun (caps up: pink image-left, blue image-right), behind everything
            for sg, cap in ((-1, 'capPink'), (1, 'capBlue')):
                a = math.radians(34); dx, dy = sg * math.sin(a), -math.cos(a)
                pu, pv = u - bun[0], v - bun[1]; t = pu * dx + pv * dy; d = abs(pu * dy - pv * dx)
                if 4 < t < 21.5 and d < 2.0:
                    m = 'pencil' if t < 14 else 'ferrule' if t < 16.6 else cap
            # bun
            if math.hypot(u - bun[0], (v - bun[1]) * 1.08) < bun[2]:
                th = math.atan2(v - bun[1], u - bun[0]); f = (th * 5 / math.pi + 0.25 * math.hypot(u, v - bun[1]) / bun[2]) % 1
                m = 'hairLo' if f < 0.13 else 'hairHi' if 0.5 < f < 0.62 and v < bun[1] else 'hair'
            # hair cap: dome over the skull, sides falling behind the jaw
            if v < 8:
                inside = (au / 21.5) ** 2.6 + ((8 - v) / 16.0) ** 2.6 < 1
            elif v < 22:
                inside = au < 21.5
            else:
                inside = v < 35 and au < 21.5 - ((v - 22) / 13.0) ** 1.5 * 9.5
            if inside:
                th = math.atan2(u, v + 6.0)                      # strands swept from the part line
                f = (th * 9 / math.pi) % 1
                m = 'hairLo' if (f < 0.1 and v > -6) or (au < 0.6 and v < 0.5) else 'hairHi' if 0.45 < f < 0.6 and -5 < v < 6 else 'hair'
            # neck, high-neck top, collar, headphones hint
            if v >= R:
                if au < 7.2 and v < 50: m = 'neck'
                if au < 8.2 and v >= 48.5: m = 'top'
                if 8.2 <= au and v >= 47.5 + max(0, au - 12) * 0.45 and au < 26: m = 'jacket'
                if 7.2 <= au < 8.2 and v >= 47.5: m = 'jacketRib'
                hd = math.hypot(au - 15.0, v - 53.5)
                if hd < 5.6: m = 'orange' if hd > 3.6 else 'hpCup'
            # face
            if abs(z) < w(y) and y < hairline(z) and v < R + 0.01:
                m = 'skin'
                if 0 <= r < R and 0 <= c < C and grid[r][c]:
                    m = grid[r][c]
            # temple strands in front of the face edge
            if 14 <= v < 45 and 17.4 <= au < (19.4 if v < 38 else 18.4) and not (v > 34 and m and m not in ('skin',)) :
                m = 'hair' if _h(r, c, 3) > 0.25 else 'hairHi'
            M[ri][ci] = m
    return M


FACE_SET = None


def render(F, M, px, D=None, ring=True, jitter=True):
    pal = {**CTX, **{k: v for k, v in F['palette'].items()}}
    if D and D.get('palette'):
        pal.update(D['palette'])
    rgb = {k: hexrgb(v) for k, v in pal.items()}; bg = hexrgb(BG)
    H, Wd = len(M), len(M[0])
    hairs = ('hair', 'hairHi', 'hairLo')
    img = np.zeros((H, Wd, 3))
    for ri in range(H):
        for ci in range(Wd):
            m = M[ri][ci]
            if m is None:
                img[ri, ci] = bg; continue
            col = rgb[m].copy(); k = 1.0
            if jitter:
                k *= 1 + 0.05 * (_h(ri, ci) - 0.5)
            if m not in CTX:                                     # a face voxel: shade under the hair (engine AO)
                near = sum(1 for dr, dc in ((-1, 0), (0, -1), (0, 1)) if 0 <= ri + dr < H and 0 <= ci + dc < Wd and M[ri + dr][ci + dc] in hairs)
                if near: k *= 0.93 if near == 1 else 0.89
            elif m == 'neck':
                k *= 0.86 if Y0 + ri < F['grid']['rows'] + 2 else 0.95
            elif m in hairs:
                k *= 1.10 - 0.0035 * (ri)
            img[ri, ci] = np.clip(col * k, 0, 255)
    big = np.repeat(np.repeat(img, px, axis=0), px, axis=1)
    if ring and px >= 6:
        e = max(1, px // 14)
        mask = np.ones((px, px)); mask[:e, :] = 0.93; mask[-e:, :] = 0.93; mask[:, :e] = 0.93; mask[:, -e:] = 0.93
        full = np.tile(mask, (H, Wd))
        fg = np.repeat(np.repeat(np.array([[m is not None for m in row] for row in M]), px, axis=0), px, axis=1)
        big = big * np.where(fg, full, 1.0)[..., None]
    return Image.fromarray(big.round().astype(np.uint8))


def head(F, dname, sel, px=16, crop=None, face_px=None):
    """render one state. crop = (c0, r0, c1, r1) in voxel cells; face_px = resample so the face (35 voxels) is this many px wide"""
    D = F['designs'][dname]
    M = scene(F, compose(F, dname, sel), D)
    base = px if not face_px else 12
    im = render(F, M, base, D)
    if crop:
        c0, r0, c1, r1 = crop
        im = im.crop(((c0 - X0) * base, (r0 - Y0) * base, (c1 - X0) * base, (r1 - Y0) * base))
    if face_px:
        k = face_px / (FACE_VOX * base)
        im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    return im


# ------------------------------------------------------------------------------------------------ sheets
def font(sz):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',):
        if Path(p).exists():
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


HEAD = (-7, -29, 39, 55)        # whole head + collar
FACE = (-6, -4, 38, 47)         # hairline to chin with a little hair
EYES = (-3, 7, 35, 26)
MOUTH = (3, 25, 29, 44)


def cell(F, dname, sel, label, px=16, crop=HEAD, sizes=(200, 60), small_crop=HEAD):
    """one labelled cell: the large render, with the true-size renders stacked to its right"""
    big = head(F, dname, sel, px, crop)
    smalls = [head(F, dname, sel, crop=small_crop, face_px=s) for s in sizes]
    f = font(max(14, px + 2)); fs = font(13)
    sw = max([s.width for s in smalls] + [0]) + 24 if smalls else 0
    Wd, H = big.width + sw + 16, max(big.height, sum(s.height + 26 for s in smalls)) + 40
    im = Image.new('RGB', (Wd, H), BG); d = ImageDraw.Draw(im)
    d.text((8, 8), label, fill='#2a2224', font=f)
    im.paste(big, (8, 36))
    y = 36
    for s, im_s in zip(sizes, smalls):
        im.paste(im_s, (big.width + 20, y)); d.text((big.width + 20, y + im_s.height + 3), f'face {s} px', fill='#5a4a44', font=fs)
        y += im_s.height + 26
    return im


def grid_sheet(cells, ncol, title=None):
    w = max(c.width for c in cells); h = max(c.height for c in cells); nrow = math.ceil(len(cells) / ncol)
    top = 44 if title else 0
    im = Image.new('RGB', (w * ncol + 8, h * nrow + top + 8), BG)
    if title:
        ImageDraw.Draw(im).text((12, 10), title, fill='#2a2224', font=font(22))
    for i, c in enumerate(cells):
        im.paste(c, (4 + (i % ncol) * w, top + 4 + (i // ncol) * h))
    return im


def sheet_candidates(F, px):
    cells = []
    for dn, D in F['designs'].items():
        for e in ('neutral', 'smile', 'sing_soft'):
            cells.append(cell(F, dn, {'emote': e}, f"{D.get('label', dn)}  /  {e}", px))
    return grid_sheet(cells, 3, 'Jade face 32x44: candidates (large = design size; right = true screen sizes)')


def sheet_emotes(F, px):
    dn = F['chosen']
    D = F['designs'][dn]
    cells = [cell(F, dn, {'emote': e}, e, px) for e, v in F['emotes'].items() if all(v[k] in D[k]['states'] for k in ('brows', 'eyes', 'mouth'))]
    return grid_sheet(cells, 4, f"Jade face 32x44: emotes, design {dn}")


def sheet_states(F, px):
    dn = F['chosen']; D = F['designs'][dn]; out = []
    for layer, crop in (('brows', EYES), ('eyes', EYES), ('mouth', MOUTH)):
        cells = [cell(F, dn, {layer: s}, f'{layer}: {s}', px, crop, sizes=(200,), small_crop=FACE) for s in D[layer]['states']]
        out.append(grid_sheet(cells, 5 if layer != 'mouth' else 6))
    w = max(o.width for o in out); im = Image.new('RGB', (w, sum(o.height for o in out) + 44), BG)
    ImageDraw.Draw(im).text((12, 10), f'Jade face 32x44: every layer state on its own (design {dn}; other layers neutral)', fill='#2a2224', font=font(22))
    y = 44
    for o in out:
        im.paste(o, (0, y)); y += o.height
    return im


def sheet_lipsync(F, px):
    dn = F['chosen']; names = [v for v in ('rest', 'M', 'F', 'U', 'O', 'E', 'A', 'sing', 'shout') if v in F['designs'][dn]['mouth']['states']]   # the engine's viseme names + the two sung vowels
    cells = [cell(F, dn, {'mouth': v}, f'viseme {v}', px, MOUTH, sizes=(200, 60), small_crop=FACE) for v in names]
    return grid_sheet(cells, 5, f'Jade face 32x44: lip-sync set, design {dn} (brows / eyes neutral)')


def sheet_blink(F, px):
    dn = F['chosen']
    cells = [cell(F, dn, {'blink': b}, f'blink {b:.2f}', px, EYES, sizes=(200, 60), small_crop=FACE) for b in (0, 0.5, 1.0, 0.5, 0)]
    return grid_sheet(cells, 5, f'Jade face 32x44: blink 0..1, design {dn}')


def sheet_look(F, px):
    dn = F['chosen']; cells = []
    for y in (1, 0, -1):
        for x in (1, 0.5, 0, -0.5, -1):
            cells.append(cell(F, dn, {'look': [x, y]}, f'look [{x:g}, {y:g}]', px, EYES, sizes=(200,), small_crop=FACE))
    return grid_sheet(cells, 5, f'Jade face 32x44: look [x, y] (x > 0 = her right = image-left; y > 0 = up), design {dn}')


def _row(tiles, gap=0):
    h = max(t.height for t in tiles); row = Image.new('RGB', (sum(t.width + gap for t in tiles), h), BG); x = 0
    for t in tiles:
        row.paste(t, (x, 0)); x += t.width + gap
    return row


def _stack(rows):
    im = Image.new('RGB', (max(r.width for r in rows), sum(r.height for r in rows)), BG); y = 0
    for r in rows:
        im.paste(r, (0, y)); y += r.height
    return im


def _label(t, text, sz=14):
    f = font(sz); w = max(t.width, round(ImageDraw.Draw(t).textlength(text, font=f)))
    c = Image.new('RGB', (w + 16, t.height + 34), BG); ImageDraw.Draw(c).text((8, 6), text, fill='#2a2224', font=f); c.paste(t, (8, 28))
    return c


def sheet_before_after(F, px):
    """current 3D head | new face (chosen design) | paper panel 1 | PixelLab sprite, at equal face widths"""
    dn = F['chosen']
    cur = Image.open(REFS / 'jade_up_head.png').convert('RGB')
    paper = Image.open(PAPER).convert('RGB')
    refs = [('current 3D head (r6)', cur.crop((110, 60, 390, 440)), 144),          # face (cheek) width in source px, measured
            ('paper panel 1 (approved likeness)', paper.crop((290, 50, 720, 600)), 260)]
    if SPRITE.exists():
        sp = Image.open(SPRITE).convert('RGBA'); bg = Image.new('RGBA', sp.size, BG); bg.alpha_composite(sp)
        refs.append(('PixelLab sprite (256 px)', bg.convert('RGB').crop((98, 4, 150, 68)), 21))
    rows = []
    for fw in (35 * 12, 200, 60):
        new = head(F, dn, {'emote': 'neutral'}, 12, HEAD) if fw == 35 * 12 else head(F, dn, {'emote': 'neutral'}, crop=HEAD, face_px=fw)
        tiles = []
        for i, (label, im, w) in enumerate(refs):
            k = fw / w; t = im.resize((round(im.width * k), round(im.height * k)), Image.NEAREST if w < 40 and k > 2 else Image.LANCZOS)
            tiles.append(_label(t, f'{label}, face {fw} px'))
            if i == 0:
                tiles.append(_label(new, f'NEW face, design {dn}, face {fw} px'))
        rows.append(_row(tiles))
    return _stack(rows)


def sheet_shape(F, px):
    """the contract skin region against the proposed jaw (data: shapeProposal), chosen design"""
    import copy
    dn = F['chosen']; P = F.get('shapeProposal')
    if not P:
        return None
    rows = []
    for label, shp in (('contract shape (r6 chin)', None), (f"proposed: {P.get('label', 'jaw')}", P)):
        G = copy.deepcopy(F)
        if shp:
            for k in ('chin', 'hairline'):
                if shp.get(k): G['shape'][k].update(shp[k])
        rows.append(_row([cell(G, dn, {'emote': e}, f'{label}  /  {e}', 12) for e in ('neutral', 'smile', 'laugh', 'shout')]))
    return _stack(rows)


SHEETS = {'candidates': sheet_candidates, 'emotes': sheet_emotes, 'states': sheet_states, 'lipsync': sheet_lipsync, 'blink': sheet_blink,
          'look': sheet_look, 'before_after': sheet_before_after, 'shape': sheet_shape}


# ------------------------------------------------------------------------------------------------ lint / set
def lint(F):
    bad = 0; leg = F['legend']; used = set()
    def chk(name, rows, w=None):
        nonlocal bad
        ws = {len(r) for r in rows}
        if len(ws) != 1 or (w and ws != {w}):
            print(f'  WIDTH {name}: {sorted(ws)} (want {w})'); bad += 1
        for r in rows:
            for ch in r:
                if ch != '.' and ch not in leg:
                    print(f'  LEGEND {name}: {ch!r}'); bad += 1
                elif ch != '.':
                    used.add(leg[ch])
    for dn, D in F['designs'].items():
        for b in D.get('static', []):
            chk(f'{dn}.static.{b["name"]}', b['rows'])
        for layer in ('brows', 'mouth'):
            sts = D[layer]['states']; first = next(iter(sts.values())); w, h = len(first[0]), len(first)
            for n, rows in sts.items():
                chk(f'{dn}.{layer}.{n}', rows, w)
                if len(rows) != h: print(f'  HEIGHT {dn}.{layer}.{n}: {len(rows)} (want {h})'); bad += 1
                if layer == 'mouth':                              # mouths should be left-right symmetric
                    for i, r in enumerate(rows):
                        if r != r[::-1]: print(f'  note: {dn}.mouth.{n} row {i} is not symmetric: {r}')
        E = D['eyes']; first = next(iter(E['states'].values()))['rows']; w, h = len(first[0]), len(first)
        for n, st in E['states'].items():
            chk(f'{dn}.eyes.{n}', st['rows'], w)
            if len(st['rows']) != h: print(f'  HEIGHT {dn}.eyes.{n}: {len(st["rows"])} (want {h})'); bad += 1
        for n, I in E.get('iris', {}).items():
            chk(f'{dn}.iris.{n}', I['rows'])
        for layer in ('brows', 'eyes', 'mouth'):
            a = D[layer]['anchor']; sts = D[layer]['states']; f0 = next(iter(sts.values())); rows = f0['rows'] if isinstance(f0, dict) else f0
            print(f'  {dn}.{layer}: rows {a[0]}..{a[0] + len(rows) - 1}, cols {a[1]}..{a[1] + len(rows[0]) - 1}' + (f' and mirrored cols {F["grid"]["cols"] - a[1] - len(rows[0])}..{F["grid"]["cols"] - 1 - a[1]}' if layer == 'eyes' else '') + f', states: {", ".join(sts)}')
    for en, e in F['emotes'].items():
        D = F['designs'][F['chosen']]
        for layer in ('brows', 'eyes', 'mouth'):
            if e.get(layer) and e[layer] not in D[layer]['states']:
                print(f'  EMOTE {en}: {layer} state {e[layer]!r} missing in the chosen design'); bad += 1
    mats = sorted(used | {'skin'})
    for m in mats:
        if m not in F['palette']: print(f'  PALETTE missing {m}'); bad += 1
    print(f'  materials used ({len(mats)}): {", ".join(mats)}')
    print('lint: OK' if not bad else f'lint: {bad} problem(s)')
    return bad


def set_rows(F, path, rows):
    o = F; keys = path.split('.')
    for k in keys[:-1]:
        o = o[int(k)] if isinstance(o, list) else o[k]
    k = keys[-1]
    tgt = o[int(k)] if isinstance(o, list) else o.get(k)
    if isinstance(tgt, dict) and 'rows' in tgt:
        tgt['rows'] = rows
    else:
        o[k] = rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=['sheets', 'tile', 'lint', 'set', 'fmt'])
    ap.add_argument('path', nargs='?')
    ap.add_argument('--data', default=str(DATA)); ap.add_argument('--out', default=str(OUT)); ap.add_argument('--only')
    ap.add_argument('--px', type=int, default=16); ap.add_argument('--design'); ap.add_argument('--emote')
    ap.add_argument('--brows'); ap.add_argument('--eyes'); ap.add_argument('--mouth'); ap.add_argument('--viseme'); ap.add_argument('--look'); ap.add_argument('--blink', type=float)
    ap.add_argument('--crop', default='head', choices=['head', 'face', 'eyes', 'mouth']); ap.add_argument('--face-px', type=int); ap.add_argument('-o')
    a = ap.parse_args()
    F = load(a.data)
    if a.cmd == 'lint':
        sys.exit(1 if lint(F) else 0)
    if a.cmd == 'fmt':
        save(F, a.data); return
    if a.cmd == 'set':
        rows = [l.rstrip('\n') for l in sys.stdin if l.strip()]
        set_rows(F, a.path, rows); save(F, a.data); print(f'set {a.path}: {len(rows)} rows'); return
    if a.cmd == 'tile':
        sel = {'emote': a.emote, 'brows': a.brows, 'eyes': a.eyes, 'mouth': a.mouth, 'viseme': a.viseme, 'blink': a.blink,
               'look': [float(v) for v in a.look.split(',')] if a.look else None}
        crop = {'head': HEAD, 'face': FACE, 'eyes': EYES, 'mouth': MOUTH}[a.crop]
        im = head(F, a.design or F['chosen'], sel, a.px, crop, a.face_px)
        im.save(a.o); print(a.o, im.size); return
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True); suffix = ''
    if a.design and a.design != F['chosen']:                    # per-design sheets for another candidate: <sheet>_<design>.png
        F['chosen'] = a.design; suffix = '_' + a.design
    for name, fn in SHEETS.items():
        if a.only and name not in a.only.split(','):
            continue
        im = fn(F, a.px)
        if im is None:
            continue
        p = out / f'{name}{suffix if name != "candidates" else ""}.png'; im.save(p); print(p, im.size)


if __name__ == '__main__':
    main()
