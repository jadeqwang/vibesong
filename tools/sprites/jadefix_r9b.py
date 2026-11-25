#!/usr/bin/env python3
"""r9b: non-face fixes on Jade's raw Hunyuan voxel model (works at any density of the same mesh frame).

  jadefix_r9b.py <in.npz> <out.npz> [--debug DIR]

1. PENCILS: remove the Hunyuan pencil voxels (non-hair colours above/behind the head in the bun region), refill the ones
   embedded in hair as hair, then build two procedural voxel pencils through the bun in an X (crossing hidden in the bun):
   yellow hex shaft with facet shading, silver ferrule with a dark ring line, rounded eraser (pink her right -x,
   blue her left +x) pointing up/out, sharpened wood cone + graphite tip pointing down behind the bun.
2. SLEEVE BANDS: strip all orange from the jacket (refill local cream), clear the off-canon arm badges, then paint ONE
   orange ring per upper arm (plane slab perpendicular to the fitted arm axis, through the chest-band height) and a clean
   horizontal chest band on the front panels. Back stays white (rings show only at the arm edges).
3. BACK LETTERING: "RARE EARTH" in a hand-made bitmap font, centred under the big pale-blue back dot, projected along -z.
4. 1420 MHz PATCH: round white patch with a black ring and "1420"/"MHz" on her LEFT upper arm (+x), centred on the band,
   projected along +x (crisp in the left profile), nudged slightly to the front.

All landmarks are given in the r9 390-grid's index units ("U" = one 390 voxel) and converted to world, so the same
numbers drive the 390 and the 520 voxelisations (same mesh, same frame). Frame: +y up, +z facing, +x = her LEFT.
"""
import argparse, json
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi

REF_VS = 0.0029351379471616104
REF_ORG = np.array([-0.21501246571469193, -0.008805413841484831, -0.1315530139200676])
U = REF_VS


def W(p):
    """390-grid index coords -> world."""
    return (np.asarray(p, float) + 0.5) * REF_VS + REF_ORG


# ---------------------------------------------------------------- colours
PINK = (236, 128, 148)
BLUE = (72, 128, 226)
YELLOW = (246, 194, 38)
WOOD = (232, 192, 142)
GRAPHITE = (58, 58, 64)
SILVER = (200, 202, 208)
GROOVE = (98, 98, 108)
INK = (26, 26, 30)
PATCH_WHITE = (240, 238, 230)


def cls(c):
    c = c.astype(np.int32)
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    mx, mn = c.max(-1), c.min(-1)
    return dict(
        hair=(mx <= 85) & (mx - mn <= 40),
        orange=(r > 140) & (r - g > 45) & (r - b > 90) & (g > 45),
        cream=(mn >= 125) & (mx - mn <= 50),
        jacket=(mx >= 95) & (mx - mn <= 55),
        paleblue=(b > r + 30) & (b > 170),
    )


# ---------------------------------------------------------------- fonts (hand-made bitmaps)
F46 = {  # 4 wide x 6 tall caps
    'R': ['###.', '#..#', '#..#', '###.', '#.#.', '#..#'],
    'A': ['.##.', '#..#', '#..#', '####', '#..#', '#..#'],
    'E': ['####', '#...', '###.', '#...', '#...', '####'],
    'T': ['###', '.#.', '.#.', '.#.', '.#.', '.#.'],
    'H': ['#..#', '#..#', '####', '#..#', '#..#', '#..#'],
    ' ': ['..', '..', '..', '..', '..', '..'],
}
F58 = {  # 5 wide x 8 tall caps
    'R': ['####.', '#...#', '#...#', '#...#', '####.', '#.#..', '#..#.', '#...#'],
    'A': ['.###.', '#...#', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'],
    'E': ['#####', '#....', '#....', '####.', '#....', '#....', '#....', '#####'],
    'T': ['#####', '..#..', '..#..', '..#..', '..#..', '..#..', '..#..', '..#..'],
    'H': ['#...#', '#...#', '#...#', '#####', '#...#', '#...#', '#...#', '#...#'],
    ' ': ['...', '...', '...', '...', '...', '...', '...', '...'],
}
D35 = {  # 3x5 patch font
    '1': ['.#.', '##.', '.#.', '.#.', '###'],
    '4': ['#.#', '#.#', '###', '..#', '..#'],
    '2': ['##.', '..#', '.#.', '#..', '###'],
    '0': ['.#.', '#.#', '#.#', '#.#', '.#.'],
    'M': ['#...#', '##.##', '#.#.#', '#...#', '#...#'],
    'H': ['#.#', '#.#', '###', '#.#', '#.#'],
    'z': ['...', '###', '.#.', '#..', '###'],
}
D46 = {  # 4x6 patch font
    '1': ['..#.', '.##.', '..#.', '..#.', '..#.', '.###'],
    '4': ['..#.', '.##.', '#.#.', '####', '..#.', '..#.'],
    '2': ['.##.', '#..#', '...#', '..#.', '.#..', '####'],
    '0': ['.##.', '#..#', '#..#', '#..#', '#..#', '.##.'],
    'M': ['#...#', '##.##', '#.#.#', '#...#', '#...#', '#...#'],
    'H': ['#..#', '#..#', '####', '#..#', '#..#', '#..#'],
    'z': ['....', '....', '####', '..#.', '.#..', '####'],
}


def text_bitmap(s, font, gap=1):
    cols = []
    for i, ch in enumerate(s):
        g = np.array([[c == '#' for c in row] for row in font[ch]], bool)
        if i:
            cols.append(np.zeros((g.shape[0], gap), bool))
        cols.append(g)
    return np.concatenate(cols, 1)


# ---------------------------------------------------------------- grid helpers
class Grid:
    def __init__(s, npz):
        z = np.load(npz)
        s.occ = z['occ'].copy()
        s.rgb = z['rgb'].copy()
        s.vs = float(z['voxel_size'])
        s.org = np.asarray(z['origin'], float)
        s.extra = {k: z[k] for k in z.files if k not in ('occ', 'rgb')}
        s.shape = np.array(s.occ.shape)
        s.k = U / s.vs                  # grid voxels per 390 voxel

    def fidx(s, w):
        return (np.asarray(w, float) - s.org) / s.vs - 0.5

    def iidx(s, w):
        return np.round(s.fidx(w)).astype(int)

    def box(s, lo, hi):
        a = np.clip(np.floor(s.fidx(lo)).astype(int), 0, s.shape)
        b = np.clip(np.ceil(s.fidx(hi)).astype(int) + 1, 0, s.shape)
        return tuple(slice(i, j) for i, j in zip(a, b))

    def centres(s, sl):
        ax = [(np.arange(q.start, q.stop) + 0.5) * s.vs + s.org[i] for i, q in enumerate(sl)]
        return np.meshgrid(*ax, indexing='ij')

    def wy(s, j):
        return (j + 0.5) * s.vs + s.org[1]


def nconv_fill(G, sl, valid, target, sigma_vox):
    """Colour `target` voxels (bool, box-shaped) with the gaussian-weighted mean of `valid` voxels' colours."""
    rgb = G.rgb[sl].astype(np.float32)
    v = valid.astype(np.float32)
    den = ndi.gaussian_filter(v, sigma_vox)
    out = np.empty(rgb.shape, np.float32)
    for c in range(3):
        out[..., c] = ndi.gaussian_filter(rgb[..., c] * v, sigma_vox) / np.maximum(den, 1e-6)
    med = np.median(rgb[valid], 0) if valid.any() else np.array([230, 225, 215], np.float32)
    weak = den < 0.02
    out[weak] = med
    sub = G.rgb[sl]
    sub[target] = np.clip(out[target], 0, 255).astype(np.uint8)
    G.rgb[sl] = sub


# ---------------------------------------------------------------- 1. pencils
def fix_pencils(G, dbg):
    idx = np.argwhere(G.occ)                            # original extents: new voxels stay inside them
    ymax_i, ext_lo, ext_hi = idx[:, 1].max(), idx.min(0), idx.max(0)
    sl = G.box(W([28, 352, -2]), W([112, 400, 46]))
    occ, rgb = G.occ[sl], G.rgb[sl]
    X, Y, Z = G.centres(sl)
    c = cls(rgb)
    warm = rgb[..., 0].astype(int) - rgb[..., 2] > 12           # yellow/brown pencil remnants (hair is neutral/cool)
    P = occ & (~c['hair'] | warm) & (Y >= W([0, 354, 0])[1]) & (Z <= W([0, 0, 44])[2])
    Hm = occ & ~P
    # refill only voxels embedded in hair: hair within reach in >= 5 of the 6 axis directions
    d = max(2, int(round(4 * G.k)))
    Hp = np.pad(Hm, d)
    n = np.zeros(occ.shape, np.int8)
    core = tuple(slice(d, -d) for _ in range(3))
    for ax in range(3):
        for sg in (-1, 1):
            hit = np.zeros(occ.shape, bool)
            for k in range(1, d + 1):
                hit |= np.roll(Hp, -sg * k, axis=ax)[core]
            n += hit
    refill = P & (n >= 5)
    occ2 = occ & ~(P & ~refill)
    occ2 = ndi.binary_fill_holes(occ2)                 # no hidden cavities left where old pencils sat
    refill = occ2 & ~Hm
    # thin dark spikes left from the old pencils' shaded faces: opened away near the removed voxels, above the bun
    r2 = max(1, int(round(1.5 * G.k)))
    ball = np.linalg.norm(np.mgrid[-r2:r2 + 1, -r2:r2 + 1, -r2:r2 + 1], axis=0) <= r2 + 0.01
    near = ndi.binary_dilation(P, iterations=max(1, int(round(2 * G.k))))
    opened = ndi.binary_opening(np.pad(occ2, r2 + 1), ball)[(slice(r2 + 1, -r2 - 1),) * 3]
    spike = occ2 & near & ~opened
    occ2 &= ~spike
    lab, nl = ndi.label(occ2)                          # floating crumbs left by the removal
    if nl > 1:
        sz = ndi.sum(occ2, lab, np.arange(1, nl + 1))
        crumbs = np.isin(lab, 1 + np.nonzero(sz < 12 * G.k ** 3)[0]) & near
        occ2 &= ~crumbs
        dbg['pencil_crumbs_removed'] = int(crumbs.sum())
    refill &= occ2
    dbg['pencil_spikes_removed'] = int(spike.sum())
    hairsrc = Hm & c['hair']
    _, ind = ndi.distance_transform_edt(~hairsrc, return_indices=True)
    sub = rgb.copy()
    rr = np.nonzero(refill)
    sub[rr] = rgb[ind[0][rr], ind[1][rr], ind[2][rr]]
    G.occ[sl] = occ2
    G.rgb[sl] = sub
    dbg['pencil_removed'] = int(P.sum()); dbg['pencil_refilled_hair'] = int(refill.sum())

    # ---- new pencils
    Hfig = 392 * U                                      # figure height incl. bun (390-grid rows 2..393)
    L = 0.125 * Hfig
    Ra = 2.0 * U                                        # hex apothem: 4 (390-)voxels across flats
    pad = 0.2 * G.vs
    bun = W([69, 371, 22])                              # top of the erasers lands on the original top row
    f = 0.70                                            # fraction of the length from the crossing to the eraser end
    ang, lean = np.radians(50), np.radians(-10)   # lean<0: erasers tilt back, tips dive into the head
    light = np.array([0.35, 0.75, 0.55]); light /= np.linalg.norm(light)
    Lc, Lg = 3.5 * Ra, 1.3 * Ra
    Lf, Le = 1.8 * Ra, 2.6 * Ra
    te, tf = L - Le, L - Le - Lf
    pens = []
    low = np.zeros(G.occ.shape, bool)                  # tip-side half of each pencil (below the crossing)
    for sx, ecol, dz in ((-1, PINK, 0.7 * U), (+1, BLUE, -0.7 * U)):
        u = np.array([sx * np.sin(ang) * np.cos(lean), np.cos(ang) * np.cos(lean), np.sin(lean)])
        u /= np.linalg.norm(u)
        C = bun + np.array([0, 0, dz])
        T = C - (1 - f) * L * u
        E = C + f * L * u
        e1 = np.cross(u, [0, 0, 1.0]); e1 /= np.linalg.norm(e1)
        e2 = np.cross(u, e1)
        if e2[2] < 0: e2 = -e2; e1 = -e1
        m = 3 * Ra
        bsl = G.box(np.minimum(T, E) - m, np.maximum(T, E) + m)
        BX, BY, BZ = G.centres(bsl)
        Pp = np.stack([BX, BY, BZ], -1) - T
        t = Pp @ u
        q = Pp - t[..., None] * u
        a, b = q @ e1, q @ e2
        rho = np.hypot(a, b)
        th = np.radians([90, 30, -30])
        hd = np.max(np.abs(a[..., None] * np.cos(th) + b[..., None] * np.sin(th)), -1)
        phi = np.degrees(np.arctan2(b, a))
        k = np.round((phi - 90) / 60) % 6
        fth = np.radians(90 + 60 * k)
        nw = np.cos(fth)[..., None] * e1 + np.sin(fth)[..., None] * e2
        fac = 0.80 + 0.22 * np.clip(nw @ light, 0, 1)
        col = np.zeros(t.shape + (3,), np.float32)
        ins = np.zeros(t.shape, bool)
        # cone (wood + graphite)
        rcone = np.maximum(Ra * 1.12 * t / Lc, 0.5 * G.vs)
        mc = (t >= 0) & (t < Lc) & (rho <= rcone + pad) & (hd <= Ra + pad)
        col[mc] = WOOD; col[mc & (t < Lg)] = GRAPHITE; ins |= mc
        # shaft
        ms = (t >= Lc) & (t < tf) & (hd <= Ra + pad)
        col[ms] = np.array(YELLOW, np.float32) * fac[ms][:, None]; ins |= ms
        # ferrule + ring line
        mf = (t >= tf) & (t < te) & (rho <= Ra * 1.15 + pad)
        col[mf] = SILVER
        mg = mf & (np.abs(t - (tf + 0.5 * Lf)) <= max(0.45 * G.vs, 0.3 * U))
        col[mg] = GROOVE; ins |= mf
        # eraser: spherocylinder end
        re = Ra * 1.02
        rlim = np.where(t <= L - re, re, np.sqrt(np.clip(re ** 2 - (t - (L - re)) ** 2, 0, None)))
        me = (t >= te) & (t <= L) & (rho <= rlim + pad)
        col[me] = ecol; ins |= me
        # keep inside the original extents (no taller figure)
        gi = np.stack(np.meshgrid(*[np.arange(s.start, s.stop) for s in bsl], indexing='ij'), -1)
        ins &= (gi[..., 1] <= ymax_i) & np.all(gi >= ext_lo, -1) & np.all(gi <= ext_hi, -1)
        o = G.occ[bsl]; cc = G.rgb[bsl]
        o[ins] = True; cc[ins] = np.clip(col[ins], 0, 255).astype(np.uint8)
        lw = low[bsl]; lw |= ins & (t < (1 - f) * L); low[bsl] = lw
        G.occ[bsl] = o; G.rgb[bsl] = cc
        pens.append(dict(side='right(-x)' if sx < 0 else 'left(+x)', tip=G.fidx(T).round(1).tolist(),
                         eraser=G.fidx(E).round(1).tolist(), voxels=int(ins.sum())))
    # tips stay hidden: tip-side voxels that end up exposed (bun underside crease) take the local hair colour
    o = G.occ[sl]
    pd = np.pad(o, 1)
    exposed = o & ~(pd[2:, 1:-1, 1:-1] & pd[:-2, 1:-1, 1:-1] & pd[1:-1, 2:, 1:-1] & pd[1:-1, :-2, 1:-1]
                    & pd[1:-1, 1:-1, 2:] & pd[1:-1, 1:-1, :-2])
    hide = exposed & low[sl]
    cur = G.rgb[sl]
    hairsrc = o & cls(cur)['hair'] & ~low[sl]
    _, ind = ndi.distance_transform_edt(~hairsrc, return_indices=True)
    hh = np.nonzero(hide)
    cur[hh] = cur[ind[0][hh], ind[1][hh], ind[2][hh]]
    G.rgb[sl] = cur
    dbg['pencil_tip_voxels_hidden'] = int(hide.sum())
    dbg['pencils'] = pens


# ---------------------------------------------------------------- 2. sleeves
def arm_axis(G, side):
    j0, j1 = G.iidx(W([0, 255, 0]))[1], G.iidx(W([0, 300, 0]))[1]
    k6 = int(round(6 * G.k))
    pts, rad = [], []
    for j in range(j0, j1 + 1):
        sl = G.occ[:, j, :]
        xs = np.nonzero(sl.any(1))[0]
        xe = xs.min() if side < 0 else xs.max()
        xi = xe + k6 if side < 0 else xe - k6
        zz = np.nonzero(sl[xi])[0]
        R = (zz.max() - zz.min() + 1) / 2
        xc = xe + R - 0.5 if side < 0 else xe - R + 0.5
        pts.append([(xc + 0.5) * G.vs + G.org[0], G.wy(j), ((zz.min() + zz.max()) / 2 + 0.5) * G.vs + G.org[2]])
        rad.append(R * G.vs)
    pts = np.array(pts)
    c0 = pts.mean(0)
    _, _, vt = np.linalg.svd(pts - c0)
    u = vt[0] if vt[0][1] > 0 else -vt[0]
    return c0, u, float(np.median(rad))


def fix_sleeves(G, dbg):
    yc = W([0, 284.5, 0])[1]
    hw = 5.0 * U
    arms = {}
    for side in (-1, 1):
        c0, u, R = arm_axis(G, side)
        s_c = (yc - c0[1]) / u[1]
        arms[side] = (c0, u, R, s_c)
        dbg['arm_' + ('right' if side < 0 else 'left')] = dict(
            centre_idx=G.fidx(c0 + s_c * u).round(1).tolist(), axis=u.round(3).tolist(),
            tilt_deg=round(float(np.degrees(np.arccos(u[1]))), 1), radius_U=round(R / U, 1))
    # band colour from the original chest band
    sl = G.box(W([0, 245, 0]), W([G.shape[0] / G.k, 300, G.shape[2] / G.k]))
    sl = (slice(0, G.shape[0]), sl[1], slice(0, G.shape[2]))
    rgb = G.rgb[sl]; occ = G.occ[sl]
    c = cls(rgb)
    orange = occ & c['orange']
    X, Y, Z = G.centres(sl)
    chest = orange & (np.abs(Y - yc) < 4 * U) & (Z > W([0, 0, 60])[2])
    band_col = np.median(rgb[chest], 0).astype(np.uint8) if chest.sum() > 20 else np.array([232, 122, 42], np.uint8)
    # warm tints left on the sleeves (pale-orange stripe remnants); arms only, no skin there
    rgbi = rgb.astype(int)
    tint = occ & (rgbi[..., 0] - rgbi[..., 2] > 35) & (rgbi[..., 0] > 110)
    armzone = np.zeros(occ.shape, bool)
    for c0, u, R, s_c in arms.values():
        Q = np.stack([X, Y, Z], -1) - c0
        sq = Q @ u
        armzone |= np.linalg.norm(Q - sq[..., None] * u, axis=-1) <= R + 3.5 * U
    orange |= tint & (armzone | (Y >= W([0, 266, 0])[1]))   # torso: above the bare midriff only
    dbg['band_colour'] = band_col.tolist(); dbg['orange_cleared'] = int(orange.sum())
    valid = occ & c['cream'] & ~orange
    nconv_fill(G, sl, valid, orange, 2.5 * G.k)

    P = np.stack([X, Y, Z], -1)
    rgb = G.rgb[sl]; c = cls(rgb)
    incyl = np.zeros(occ.shape, bool)
    for side, (c0, u, R, s_c) in arms.items():
        Q = P - c0
        s = Q @ u
        d = np.linalg.norm(Q - s[..., None] * u, axis=-1)
        cyl = d <= R + 3.5 * U
        incyl |= cyl & (np.abs(s - s_c) <= 14 * U)
        # clear off-canon badges on the upper arm (dark / blue / grey-blue marks)
        mxx = rgb.astype(int).max(-1)
        badge = occ & cyl & (Y > W([0, 276, 0])[1]) & (Y < W([0, 305, 0])[1]) & \
            ((mxx < 150) | (rgb[..., 2].astype(int) - rgb[..., 0] > 12))
        valid = occ & c['cream'] & ~badge
        nconv_fill(G, sl, valid, badge, 2.5 * G.k)
        dbg['badge_cleared_' + ('right' if side < 0 else 'left')] = int(badge.sum())
        rgb = G.rgb[sl]; c = cls(rgb)
        ring = occ & cyl & (np.abs(s - s_c) <= hw) & c['jacket']
        sub = G.rgb[sl]; sub[ring] = band_col; G.rgb[sl] = sub
        dbg['ring_' + ('right' if side < 0 else 'left')] = int(ring.sum())
    # chest band: front panels only, flat horizontal slab
    rgb = G.rgb[sl]; c = cls(rgb)
    f = ndi.gaussian_filter(occ.astype(np.float32), 1.6 * G.k)
    nz = -np.gradient(f, axis=2)
    front = occ & c['jacket'] & (np.abs(Y - yc) <= hw) & (Z > W([0, 0, 47])[2]) & (nz > -0.02) & ~incyl
    sub = G.rgb[sl]; sub[front] = band_col; G.rgb[sl] = sub
    dbg['chest_band'] = int(front.sum())
    return arms, band_col


# ---------------------------------------------------------------- 3. back lettering
def fix_back(G, dbg):
    sl = G.box(W([36, 280, -2]), W([102, 325, 40]))
    occ, rgb = G.occ[sl], G.rgb[sl]
    c = cls(rgb)
    pb = occ & c['paleblue']
    ii = np.argwhere(pb) + [s.start for s in sl]
    dot_cx = (ii[:, 0].min() + ii[:, 0].max()) / 2
    dot_bot = ii[:, 1].min()
    dbg['back_dot'] = dict(cx=float(dot_cx), bottom=int(dot_bot), top=int(ii[:, 1].max()),
                           diam=int(ii[:, 0].max() - ii[:, 0].min() + 1))
    font = F46 if G.vs > 0.0025 else F58
    bm = text_bitmap('RARE EARTH', font)
    h, w = bm.shape
    gap = int(round(2.5 * G.k))
    top = dot_bot - 1 - gap
    x_left_img = int(round(dot_cx + (w - 1) / 2))           # back view: image-right = -x
    # clean the back panel around/below the text (old smeared Hunyuan lettering) to the local cream
    cx0, cx1 = G.iidx(W([40, 0, 0]))[0], G.iidx(W([98, 0, 0]))[0]
    cy0 = G.iidx(W([0, 258, 0]))[1]
    dep = int(round(4 * G.k))
    tgt = np.zeros(G.occ.shape, bool)
    for x in range(cx0, cx1 + 1):
        for y in range(cy0, dot_bot - 1):
            zz = np.nonzero(G.occ[x, y])[0]
            if len(zz) and zz[0] < G.fidx(W([0, 0, 40]))[2]:
                tgt[x, y, zz[0]:zz[0] + dep] = True
    bsl = (slice(cx0 - 8, cx1 + 9), slice(cy0 - 8, dot_bot + 1), slice(0, G.shape[2]))
    sub = G.rgb[bsl].astype(int); T = tgt[bsl]
    lum = sub.mean(-1)
    medl = np.median(lum[T])
    sat = sub.max(-1) - sub.min(-1)
    medc = np.median(sub[T], 0)
    dev = np.abs(sub - medc).sum(-1)
    smear = T & ((lum < medl - 9) | (sat > 30) | (dev > 22)) & ~cls(G.rgb[bsl])['paleblue']
    good = G.occ[bsl] & cls(G.rgb[bsl])['cream'] & ~smear & (lum >= medl - 9) & (dev <= 22)
    nconv_fill(G, bsl, good, smear, 3.0 * G.k)
    dbg['back_smear_cleared'] = int(smear.sum())
    # paint
    zs = []
    dp = max(2, int(round(2 * G.k)))
    for r in range(h):
        for cc in range(w):
            if not bm[r, cc]:
                continue
            x, y = x_left_img - cc, top - r
            zz = np.nonzero(G.occ[x, y])[0]
            z0 = zz[0]; zs.append(z0)
            G.rgb[x, y, z0:z0 + dp] = INK
    dbg['back_text'] = dict(font=f'{w}x{h}', x=[x_left_img - w + 1, x_left_img], y=[top - h + 1, top],
                            zmin_range=[int(min(zs)), int(max(zs))])


# ---------------------------------------------------------------- 4. 1420 MHz patch
def patch_bitmap(rp, ring_w):
    n = 2 * int(np.ceil(rp)) + 1
    cc = n // 2
    yy, xx = np.mgrid[:n, :n] - cc
    d = np.hypot(xx, yy)
    disc = d <= rp + 0.5
    ring = disc & (d >= rp + 0.5 - ring_w)
    lim = rp + 0.5 - ring_w - 0.6
    for font, lines in ((D46, ('1420', 'MHz')), (D35, ('1420', 'MHz')), (D46, ('1420',)), (D35, ('1420',))):
        bms = [text_bitmap(s, font) for s in lines]
        tot = sum(b.shape[0] for b in bms) + (len(bms) - 1)
        ink = np.zeros((n, n), bool)
        r0 = cc - (tot - 1) // 2 - ((tot - 1) % 2 > 0 and 0)
        r0 = cc - tot // 2
        ok = True
        for b in bms:
            hh, ww = b.shape
            c0 = cc - ww // 2
            if r0 < 0 or c0 < 0 or r0 + hh > n or c0 + ww > n:
                ok = False; break
            ink[r0:r0 + hh, c0:c0 + ww] |= b
            r0 += hh + 1
        if ok and not (ink & (d > lim)).any():
            return disc, ring, ink, (len(font['1'][0]), len(font['1'])), lines
    return disc, ring, np.zeros((n, n), bool), None, ()


def fix_patch(G, arms, dbg):
    c0, u, R, s_c = arms[1]
    Pc = c0 + s_c * u
    n = np.array([np.cos(np.radians(6)), 0, np.sin(np.radians(6))])
    n -= (n @ u) * u; n /= np.linalg.norm(n)
    # march to the surface
    p = Pc.copy()
    for _ in range(400):
        q = p + n * 0.5 * G.vs
        i = G.iidx(q)
        if not G.occ[tuple(i)]:
            break
        p = q
    S = G.iidx(p)
    rp = 0.42 * (2 * R) / G.vs                 # patch diameter ~0.84 of the sleeve (sheet ~0.7; bigger so 1420/MHz fits)
    ring_w = 1.0 if G.k > 0.9 else 1.6 * G.k
    disc, ring, ink, fsz, lines = patch_bitmap(rp, ring_w)
    nn = disc.shape[0]; cc = nn // 2
    xa = G.iidx(Pc)[0]
    dp = 1                                     # top layer + 1: steep walls stay cream (no smeared ink)
    for r in range(nn):
        for k in range(nn):
            if not disc[r, k]:
                continue
            y, z = S[1] + (cc - r), S[2] + (cc - k)      # left-profile view: image-right = -z
            col = G.occ[xa:, y, z]
            xs = np.nonzero(col)[0]
            if not len(xs):
                continue
            x1 = xa + xs.max()
            colr = INK if (ring[r, k] or ink[r, k]) else PATCH_WHITE
            G.rgb[max(x1 - dp, xa):x1 + 1, y, z] = colr
    dbg['patch'] = dict(centre_idx=S.tolist(), diam_vox=int(nn), font=fsz, lines=list(lines))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('inp'); ap.add_argument('out'); ap.add_argument('--debug')
    a = ap.parse_args()
    G = Grid(a.inp)
    dbg = dict(inp=a.inp, vs=G.vs, k=G.k)
    fix_pencils(G, dbg)
    arms, _ = fix_sleeves(G, dbg)
    fix_back(G, dbg)
    fix_patch(G, arms, dbg)
    np.savez_compressed(a.out, occ=G.occ, rgb=G.rgb, **G.extra)
    if a.debug:
        Path(a.debug).mkdir(parents=True, exist_ok=True)
        (Path(a.debug) / (Path(a.out).stem + '_debug.json')).write_text(json.dumps(dbg, indent=1, default=float))
    print(json.dumps(dbg, default=float))


if __name__ == '__main__':
    main()
