"""Build the hi-res (264x248 frame, anchor [132,247], front edge x=236) Eraser strips from PixelLab frames.
Usage: build.py            -> writes strips to assets/sprites/pixellab/eraser_trial/ + previews
Inputs: _work/hi/<anim>/frame_NNN.png (256x256 canvases from object c666118b...)."""
import sys, os, json; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from lib import *
from scipy import ndimage
V2 = os.environ.get('ERASER_VER') == 'v2'
HI = T + ('_work/v2/' if V2 else '_work/hi/')
OUT = T + ('v2/' if V2 else '')
FW2, FH2, AX2, AY2, FRONT2 = 264, 248, 132, 247, 236
PAD = 128
OFF = (31 - PAD, -2 - PAD)            # (after PAD)  256 canvas -> frame: base right edge 205 -> 236, bottom 250 -> 247
NCOL = 26 if V2 else 22

def load(anim, idx):
    out = []
    for i in idx:
        f = drop_specks(hard_alpha(Image.open(f'{HI}{anim}/frame_{i:03d}.png')), 6)
        o = Image.new('RGBA', (f.width + 2 * PAD, f.height + 2 * PAD), (0, 0, 0, 0)); o.alpha_composite(f, (PAD + XSHIFT.get(anim, 0), PAD)); out.append(o)
    return out

def body_mask(im):
    a = np.array(im)[..., 3] > 0; lab, n = ndimage.label(a)
    if n == 0: return a
    sizes = ndimage.sum(a, lab, range(1, n + 1)); return lab == (1 + int(np.argmax(sizes)))

def contact(im, band=8):
    """(bottom_y, left_x, right_x) of the body's ground contact."""
    m = body_mask(im); ys = np.where(m.any(1))[0]; by = ys.max(); xs = np.where(m[by - band:by + 1].any(0))[0]
    return by, xs.min(), xs.max()

def shift(im, dx, dy):
    o = Image.new('RGBA', im.size, (0, 0, 0, 0)); o.alpha_composite(im, (max(dx, 0), max(dy, 0)), (max(-dx, 0), max(-dy, 0))); return o

def to_frame(im, size=(FW2, FH2), off=OFF):
    o = Image.new('RGBA', size, (0, 0, 0, 0)); x, y = off
    o.alpha_composite(im, (max(x, 0), max(y, 0)), (max(-x, 0), max(-y, 0))); return o

def strip(frames):
    w, h = frames[0].size; s = Image.new('RGBA', (w * len(frames), h), (0, 0, 0, 0))
    for k, f in enumerate(frames): s.alpha_composite(f, (k * w, 0))
    return s

def ground(im, by=249 + PAD):
    """put the body's lowest row on canvas row `by`."""
    b, _, _ = contact(im); return shift(im, 0, by - b)

def remove_below(im, seed_rows=3, lum_thr=62):
    """flood from the bottom rows through non-outline pixels: deletes a pedestal/shadow slab drawn under the body."""
    a = np.array(im); op = a[..., 3] > 0; lum = a[..., :3].astype(int).sum(-1) / 3
    pass_ = op & (lum >= lum_thr); lab, n = ndimage.label(pass_)
    ys = np.where(op.any(1))[0]; by = ys.max(); ids = set(np.unique(lab[by - seed_rows:by + 1])) - {0}
    kill = np.isin(lab, list(ids))
    kill = ndimage.binary_dilation(kill, iterations=2) & op & ~ndimage.binary_dilation(body_core(a, kill), iterations=0)
    a[kill] = 0; return drop_specks(Image.fromarray(a), 40)

def body_core(a, kill): return np.zeros(kill.shape, bool)

def add_lids(im, frac=0.38, lid=(120, 118, 125, 255), line=(26, 24, 29, 255), min_px=120):
    """heavy upper lids over wide-open eyes (Jade's 2026-10-16 note: the Eraser keeps its lids in every pose)."""
    a = np.array(im); white = (a[..., :3].min(-1) > 235) & (a[..., 3] > 0); lab, n = ndimage.label(white)
    for k in range(1, n + 1):
        m = lab == k
        if m.sum() < min_px: continue
        ys, xs = np.where(m); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max(); cut = int(round(y0 + frac * (y1 - y0)))
        hull = ndimage.binary_fill_holes(ndimage.binary_closing(m, iterations=3) | m)
        for y in range(y0, cut + 1):
            row = hull[y]; a[y, row] = line if y == cut else lid
    return Image.fromarray(a)

def clean_bottom(im, rows=24, lum_thr=62):
    """paint out dark interior marks (the 'grass tuft' the model drew at the skid contact point) in the body's bottom rows."""
    a = np.array(im); op = a[..., 3] > 0; inner = ndimage.binary_erosion(op, iterations=3)
    lum = a[..., :3].astype(int).sum(-1) / 3; by = np.where(op.any(1))[0].max()
    band = np.zeros_like(op); band[by - rows:by + 1] = True
    bad = inner & band & (lum < lum_thr); bad = ndimage.binary_dilation(bad, iterations=1) & inner & band
    ys, xs = np.where(bad)
    for y, x in zip(ys, xs):
        r = a[max(y - 9, 0):y + 2, max(x - 9, 0):x + 10].reshape(-1, 4); ok = r[(r[:, 3] > 0) & (r[:, :3].astype(int).sum(-1) / 3 >= lum_thr + 20)]
        if len(ok): a[y, x] = Counter(map(tuple, ok)).most_common(1)[0][0]
    return Image.fromarray(a)

def dered(im):
    """red tongue in the 'o' mouth / orange skid sparks -> dark (keeps the grey canon)."""
    a = np.array(im); r, g, b = (a[..., k].astype(int) for k in range(3)); m = (a[..., 3] > 0) & (r > 140) & (r - g > 70) & (r - b > 50); a[m] = (34, 26, 30, 255); return Image.fromarray(a)

def round_cut(im, R=10, min_run=40):
    """a fist cut flat by the 256 px generation canvas: carve the flat left edge of the fist into a rounded one (silhouette closes inside the frame)."""
    a = np.array(im); op = a[..., 3] > 0; cols = np.where(body_mask(im).any(0))[0]
    if not len(cols): return im
    x0 = cols.min(); rows = np.where(op[:, x0])[0]
    if len(rows) < min_run: return im
    lum = a[..., :3].astype(int).sum(-1) / 3; top = rows.min(); y = top + 10
    while y < rows.max() and lum[y, x0 + 5] > 78: y += 1          # fist = the lighter block at the top of the run; below it is the dark body shadow
    bot = y; cy = (top + bot) / 2; ry = (bot - top) / 2 + 1
    if bot - top < 20: return im
    for d in range(R):
        lim = ry * np.sqrt(max(0.0, 1 - ((R - d) / R) ** 2))
        for yy in range(top - 6, bot + 1):
            if abs(yy - cy) > lim: a[yy, x0 + d] = 0
        for yy in range(bot + 1, bot + 15):                       # under the fist: slope back out to the body's back edge
            if d < 4 * (1 - (yy - bot) / 14): a[yy, x0 + d] = 0
    return drop_specks(Image.fromarray(a), 6)

def pink(im):
    """grey rubber -> pink (redeemed). Neutral greys are remapped by luminance; cream sleeve, blue stripes, eye whites and outline stay."""
    ramp = [(40, (120, 28, 58)), (95, (214, 71, 111)), (125, (239, 101, 135)), (150, (252, 119, 148)), (185, (252, 151, 174)), (215, (253, 178, 193))]
    a = np.array(im).astype(int); rgb = a[..., :3]; lum = rgb.sum(-1) / 3; chroma = rgb.max(-1) - rgb.min(-1)
    m = (a[..., 3] > 0) & (chroma < 16) & (lum > 55) & (lum < 232)
    L = [r[0] for r in ramp]
    for c in range(3): a[..., c] = np.where(m, np.interp(lum, L, [r[1][c] for r in ramp]), a[..., c])
    return Image.fromarray(a.astype(np.uint8))

EXTRA = [(254, 254, 254), (236, 228, 207), (81, 117, 170), (26, 24, 29), (168, 208, 236), (104, 160, 214), (58, 96, 150)]
def finish(frames, pal_src, n=None):
    """shared palette = median-cut of the base frame (n colours) + forced whites/cream/blue/outline/sweat blues."""
    n = n or NCOL - len(EXTRA)
    px = np.concatenate([np.array(i)[np.array(i)[..., 3] > 0][:, :3] for i in pal_src])
    q = Image.fromarray(px.reshape(1, -1, 3), 'RGB').quantize(n, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    cols = [tuple(q.getpalette()[i * 3:i * 3 + 3]) for i in range(n)] + EXTRA
    C = np.array(cols, int); out = []
    for f in frames:
        a = np.array(hard_alpha(f)); m = a[..., 3] > 0; p = a[m][:, :3].astype(int)
        idx = ((p[:, None, :] - C[None]) ** 2 * np.array([2, 4, 3])).sum(-1).argmin(1); a[m, :3] = C[idx]; out.append(Image.fromarray(a))
    return out

def epx(im):
    a = np.array(im); h, w = a.shape[:2]; o = np.repeat(np.repeat(a, 2, 0), 2, 1); eq = lambda p, q: (p == q).all()
    for y in range(h):
        for x in range(w):
            A = a[y - 1, x] if y else a[y, x]; B = a[y, x + 1] if x < w - 1 else a[y, x]; C = a[y, x - 1] if x else a[y, x]; D = a[y + 1, x] if y < h - 1 else a[y, x]
            if eq(C, A) and not eq(C, D) and not eq(A, B): o[2 * y, 2 * x] = A
            if eq(A, B) and not eq(A, C) and not eq(B, D): o[2 * y, 2 * x + 1] = B
            if eq(D, C) and not eq(D, B) and not eq(C, A): o[2 * y + 1, 2 * x] = C
            if eq(B, D) and not eq(B, A) and not eq(D, C): o[2 * y + 1, 2 * x + 1] = D
    return Image.fromarray(o)

def main():
    global OFF
    base = load(CHASE, [0])[0]
    by0, bl0, br0 = contact(base)
    if V2: OFF = (FRONT2 + 4 - int(np.where(body_mask(base).any(0))[0].max()) + FRONT_ADJ, OFF[1])   # v2: forward-most point of the rest pose (fist) sits 4 px past the rubbing edge, like the old strip's hand
    out = {}
    # ---- chase: 8-frame scrub loop, x travel halved so the lunge stays inside the frame
    ch = load(CHASE, CHASE_IDX); fr = []
    for f in ch:
        if V2: a = np.array(f); a[by0 + 1:] = 0; f = drop_specks(Image.fromarray(a), 6)   # cut the ground-shadow streak the model drew under the body
        b, l, r = contact(f); dx = ((l + r) / 2 - (bl0 + br0) / 2)
        f = shift(f, -int(round(dx * (1 - TRAVEL))), by0 - b)
        fr.append(round_cut(f) if V2 else f)
    out['chase'] = fr
    # ---- blink: shut, annoyed half-lid
    out['blink'] = load('blink', [2, 4])
    # ---- skid: brake, hardest lean, nearly stopped
    def lidcol(f):
        a = np.array(f); px = a[a[..., 3] > 0]; px = px[(px[:, :3].astype(int).sum(1) / 3 > 100)]; return tuple(int(v) for v in Counter(map(tuple, px)).most_common(1)[0][0])
    sk = [add_lids(ground(dered(f)), LID_FRAC, lid=lidcol(f)) if V2 else clean_bottom(add_lids(ground(f))) for f in load('skid', SKID_IDX)]
    out['skid'] = [shift(f, br0 - contact(f)[2], 0) for f in sk]
    # ---- peer
    pe = [ground(f if V2 else remove_below(f)) for f in load('peer', PEER_IDX)]
    out['peer'] = [shift(f, ((254 if V2 else 228) - OFF[0] - 1) - np.where(body_mask(f).any(0))[0].max(), 0) for f in pe]
    # ---- leap = chase rotated -12 deg about the feet (same as kaizo_poses.js does today), from frame 0 of the loop
    if os.path.isdir(HI + 'leap') and LEAP_IDX: out['leap'] = [ground(f) for f in load('leap', LEAP_IDX)]
    if os.path.isdir(HI + 'happy') and HAPPY_IDX: out['redeemed'] = [pink(ground(f)) for f in load('happy', HAPPY_IDX)]
    pal_src = [base]
    meta = {}
    for k, frames in out.items():
        frames = [outline_fix(f) if k != 'redeemed' else f for f in finish(frames, pal_src if k != 'redeemed' else frames)]
        size, off, anchor = ((248, 248), (OFF[0] - 8, OFF[1]), [124, 247]) if k == 'redeemed' else ((FW2, FH2), OFF, [AX2, AY2])
        if V2 and k == 'redeemed':   # open arms are ~246 px wide: centre each frame's bbox in the 248 frame
            frames = [shift(f, (124 - off[0]) - (f.getbbox()[0] + f.getbbox()[2]) // 2, 0) for f in frames]
        ff = [to_frame(f, size, off) for f in frames]; out[k] = ff
        s = strip(ff); s.save(f'{OUT}eraser_{k}_hi.png')
        meta[f'eraser_{k}_hi'] = dict(file=f'eraser_{k}_hi.png', frame_w=size[0], frame_h=size[1], frames=len(ff), anchor=anchor, fps=FPS.get(k, 6), loop=k in ('chase', 'peer', 'redeemed'),
                                    colors=len(s.getcolors(99999)) - 1, bboxes=[list(f.getbbox()) for f in ff])
        sheet(ff, 1, cols=4).save(f'{OUT}previews/{k}_hi_sheet.png')
    # ---- loom (248x352 = 2x of 124x176, anchor [124,351]) + pink variant
    if os.path.exists(T + '_work/hi/loom.png'):
        lm = drop_specks(hard_alpha(Image.open(T + '_work/hi/loom.png')), 20)
        for nm, im in (('loom', outline_fix(finish([lm], [lm], NCOL - len(EXTRA))[0])), ('loom_pink', finish([pink(lm)], [pink(lm)])[0])):
            im.save(f'{OUT}eraser_{nm}_hi.png'); meta[f'eraser_{nm}_hi'] = dict(file=f'eraser_{nm}_hi.png', frame_w=248, frame_h=352, frames=1, anchor=[124, 351], fps=8, loop=False, colors=len(im.getcolors(99999)) - 1)
    # ---- smear overlay: EPX 2x of the current 4-level strip (same registration, x2)
    if not V2:
        sm = Image.open(ROOT + 'assets/sprites/eraser_smear_x2.png').convert('RGBA'); e = epx(sm); e.save(T + 'eraser_smear_hi.png')
    if not V2: meta['eraser_smear_hi'] = dict(file='eraser_smear_hi.png', frame_w=264, frame_h=248, frames=4, anchor=[132, 247], fps=1, loop=False, note='EPX 2x of eraser_smear_x2; skid_offset needs re-measuring on the new skid frames')
    json.dump(meta, open(OUT + 'sprites_hi.json', 'w'), indent=1)
    for k, v in meta.items(): print(k, v.get('frames'), v.get('colors'), v.get('bboxes'))

CHASE, CHASE_IDX, TRAVEL = 'chase_pmm', [1, 2, 3, 4, 5, 6, 7, 8], 0.4
SKID_IDX, PEER_IDX, LEAP_IDX, HAPPY_IDX = [3, 5, 8], [4, 6], [8], [4, 7, 8]
FPS = dict(chase=10, blink=4, skid=8, peer=3, leap=12, redeemed=6)
FRONT_ADJ = 0; XSHIFT = {}; LID_FRAC = 0.38
if V2:
    import importlib.util
    spec = importlib.util.spec_from_file_location('v2cfg', __file__.rsplit('/', 1)[0] + '/v2cfg.py'); c = importlib.util.module_from_spec(spec); spec.loader.exec_module(c)
    CHASE, CHASE_IDX, TRAVEL, SKID_IDX, PEER_IDX, LEAP_IDX, HAPPY_IDX, FRONT_ADJ = c.CHASE, c.CHASE_IDX, c.TRAVEL, c.SKID_IDX, c.PEER_IDX, c.LEAP_IDX, c.HAPPY_IDX, c.FRONT_ADJ
    FPS.update(getattr(c, 'FPS', {})); XSHIFT = c.XSHIFT; LID_FRAC = c.LID_FRAC
if __name__ == '__main__': main()
