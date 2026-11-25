#!/usr/bin/env python3
"""r9d guitar / hand repaint (imported by fix_r9d.py). Colour only (no geometry). Shapes are authored in the FRONT
projection of the 520 grid (x, y index coords read off r9d/work_mc/gmap_<char>.png) and carried to any H via world units.

Fretboard (both): a 2D strip around the neck centre line (end -> nut). Surface voxels in the strip within 2 voxels of the
column's front-most voxel and not skin -> rosewood board with 12-TET fret lines (frets 1..21 between nut and `end`, drawn
only where spacing >= 2.1 voxels of the current grid) and pearl dot inlays (3 5 7 9 12x2 15 17 19 21). Deeper strip voxels
-> neck-back wood. Headstock: near-white bleed -> headstock wood (tuner greys kept).
Charlie top: frontmost voxels near the fitted top plane inside the filled top outline -> honey spruce, thin muted binding,
dark soundhole + rosette, tortoise teardrop pickguard under the soundhole (replaces the brown smear), bridge + saddle.
Max fretting hand: 3 soft finger-gap lines across the part of the hand over the board.
"""
import numpy as np
from scipy import ndimage as ndi
import fix_r9d as F

ROSE = np.array([56, 34, 24.]); FRET = np.array([150, 142, 130.]); PEARL = np.array([232, 226, 210.])
DOTS = [3, 5, 7, 9, 15, 17, 19, 21]


def front(occ):
    any_ = occ.any(2); zf = np.where(any_, occ.shape[2] - 1 - np.argmax(occ[:, :, ::-1], 2), -1)
    return any_, zf


def skin_like(rgb, med, tol=(0.2, 0.05)):
    L = F.lab(rgb.astype(np.float64))
    return (np.abs(L[..., 0] - med[0]) < tol[0]) & (np.hypot(L[..., 1] - med[1], L[..., 2] - med[2]) < tol[1])


def neck(sp, G, V, gs, med):
    occ, rgb = V['occ'], V['rgb'].astype(np.float64)
    X, Y, Z = occ.shape
    e = G.p(gs['end']); n = G.p(gs['nut'])
    ax = n - e; Lax = np.linalg.norm(ax); ax /= Lax
    pp = np.array([-ax[1], ax[0]])                      # perpendicular (2D)
    hw = gs['hw'] * G.k
    xi, yi = np.meshgrid(np.arange(X), np.arange(Y), indexing='ij')
    rel = np.stack([xi - e[0], yi - e[1]], -1)
    t = rel @ ax; u = rel @ pp
    strip = (t >= -0.5) & (t <= Lax + 0.5) & (np.abs(u) <= hw)
    any_, zf = front(occ)
    surf = F.surface(occ)
    zz = np.arange(Z)[None, None, :]
    in3 = strip[..., None] & surf
    boardz = in3 & (zz >= zf[..., None] - 2) & any_[..., None]
    # hands = LARGE connected skin-like components (pale fretboard specks are skin-like in colour but tiny)
    skc = skin_like(rgb, med) & surf
    lbl, nl = ndi.label(skc, np.ones((3, 3, 3)))
    szs = ndi.sum(skc, lbl, range(1, nl + 1))
    sk = np.isin(lbl, 1 + np.flatnonzero(szs >= 150 * G.k ** 2))
    board = boardz & ~sk
    backv = in3 & ~boardz & ~sk & (zz >= zf[..., None] - gs.get('depth', 9) * G.k)
    # neck back: only wood-coloured voxels (warm, b > 0.03 OKLab) close to the board -- sleeves / shirt behind the neck
    # sat in the same 2D strip and got painted tan
    bvi = np.argwhere(backv)
    Lb = F.lab(rgb[backv])
    near_b = ndi.distance_transform_edt(~board) <= 5 * G.k
    okb = (Lb[:, 2] > 0.03) & near_b[backv]
    backv[tuple(bvi[~okb].T)] = False
    out = rgb.copy()
    rng = np.random.default_rng(1)
    grain = ndi.gaussian_filter(rng.standard_normal((X, Y)), (0.6, 0.6)) * 0.06
    # board base with along-axis grain
    bc = ROSE[None] * (1 + grain[..., None])
    s_nut = Lax - t                                      # distance from the nut in this grid's voxels
    scale = Lax / (1 - 2 ** (-21 / 12))                   # 21st fret at `end`
    fpos = scale * (1 - 2 ** (-np.arange(1, 22) / 12))
    fret = np.zeros((X, Y), bool); dot = np.zeros((X, Y), bool)
    prev = 0.0
    for i, f in enumerate(fpos, 1):
        if f - prev >= 2.1:
            fret |= np.abs(s_nut - f) < 0.5
        mid = 0.5 * (prev + f)
        rd = max(0.9, 0.85 * G.k) if G.k >= 1 else 0.75
        if i in DOTS:
            dot |= (np.hypot(s_nut - mid, u) <= rd)
        if i == 12:
            dot |= (np.hypot(s_nut - mid, u - 0.45 * hw) <= rd) | (np.hypot(s_nut - mid, u + 0.45 * hw) <= rd)
        prev = f
    col2 = bc.copy()
    col2[fret] = FRET; col2[dot] = PEARL
    edge = np.abs(u) > hw - 0.8                          # board edge a touch darker (binding-free rosewood edge)
    col2[edge & ~fret] *= 0.8
    bi = np.argwhere(board)
    out[board] = col2[bi[:, 0], bi[:, 1]]
    out[backv] = np.array(gs['back'], float)
    # headstock: whites -> headstock wood
    if 'head_box' in gs:
        hb = F.box_mask(G, occ.shape, gs['head_box'])
        Lh = np.zeros(occ.shape, np.float32); Lh[hb & surf] = F.lab(rgb[hb & surf])[:, 0]
        wh = hb & surf & (Lh > gs.get('head_white', 0.84))
        out[wh] = np.array(gs['head_col'], float)
        if gs.get('pg_box'):                              # pickguard specks: 2D median of the front colour map
            pass
        if gs.get('head_specks'):                         # pale specks on a dark headstock = tuner buttons -> silver
            sp_ = hb & surf & (Lh > 0.55) & ~sk
            out[sp_] = np.array([184, 180, 172.])
        print('  headstock whites', int(wh.sum()))
    V['rgb'] = out.clip(0, 255).astype(np.uint8)
    V['painted'] = V.get('painted', np.zeros(occ.shape, bool)) | board | backv
    print('  board', int(board.sum()), 'frets', int((fret & strip).sum()), 'back', int(backv.sum()))
    return dict(ax=ax, pp=pp, e=e, n=n, Lax=Lax, hw=hw, strip=strip, t=t, u=u)


def despeck2d(sp, G, V, box, thr=0.10):
    """Isolated specks on a flat painted part (Max's pickguard): front-most voxels whose OKLab L differs from the 3x3
    median of the front colour map by > thr take that median colour (2x2+ features like pickups / knobs survive)."""
    occ, rgb = V['occ'], V['rgb']
    X, Y, Z = occ.shape
    any_, zf = front(occ)
    lo = np.floor(G.p(box[0][:2])).astype(int); hi = np.ceil(G.p(box[1][:2])).astype(int)
    fc = rgb[np.arange(X)[:, None], np.arange(Y)[None], np.maximum(zf, 0)].astype(np.float64)
    med = np.stack([ndi.median_filter(fc[..., i], 3) for i in range(3)], -1)
    d = np.abs(F.lab(fc)[..., 0] - F.lab(med)[..., 0])
    m = np.zeros((X, Y), bool); m[max(lo[0], 0):hi[0], max(lo[1], 0):hi[1]] = True
    m &= any_ & (d > thr)
    ii = np.argwhere(m)
    out = rgb.copy()
    for dz in (0, 1):
        zz = np.maximum(zf[m] - dz, 0)
        ok = occ[ii[:, 0], ii[:, 1], zz]
        out[ii[ok, 0], ii[ok, 1], zz[ok]] = med[m][ok].clip(0, 255).astype(np.uint8)
    V['rgb'] = out
    print('  despeck2d', int(m.sum()))


def fingers(sp, G, V, gs, nk, med):
    """Soft finger-gap lines on the fretting hand where it lies over / beside the board (Max's mitten)."""
    occ, rgb = V['occ'], V['rgb'].astype(np.float64)
    surf = F.surface(occ)
    hb = F.box_mask(G, occ.shape, gs['hand_box'])
    sk = skin_like(rgb, med) & surf & hb
    X, Y, Z = occ.shape
    xi, yi = np.meshgrid(np.arange(X), np.arange(Y), indexing='ij')
    rel = np.stack([xi - nk['e'][0], yi - nk['e'][1]], -1)
    t = rel @ nk['ax']
    out = rgb.copy()
    gap = np.zeros((X, Y), bool)
    uu = rel @ nk['pp']
    for c in gs['finger_t']:                              # positions along the neck (520 voxels from the end)
        gap |= (np.abs(t - c * G.k) < 0.5) & (np.abs(uu) < nk['hw'] + 3.5 * G.k)
    m = sk & gap[..., None]
    out[m] = out[m] * 0.80
    V['rgb'] = out.clip(0, 255).astype(np.uint8)
    print('  finger gaps', int(m.sum()))


def top_charlie(sp, G, V, gs, nk, med):
    occ, rgb = V['occ'], V['rgb'].astype(np.float64)
    X, Y, Z = occ.shape
    any_, zf = front(occ)
    surf = F.surface(occ)
    xi, yi = np.meshgrid(np.arange(X), np.arange(Y), indexing='ij')
    bb = F.box_mask(G, occ.shape, gs['body_box'])[..., 0] if False else None
    lo = np.floor(G.p(gs['body_box'][0][:2])).astype(int); hi = np.ceil(G.p(gs['body_box'][1][:2])).astype(int)
    box2 = np.zeros((X, Y), bool); box2[max(lo[0], 0):hi[0], max(lo[1], 0):hi[1]] = True
    fc = rgb[np.arange(X)[:, None], np.arange(Y)[None], np.maximum(zf, 0)]
    Lf = F.lab(fc)
    ch = np.hypot(Lf[..., 1], Lf[..., 2])
    skin2 = skin_like(fc, med, (0.12, 0.028)) & any_ & (Lf[..., 0] < 0.93)
    orange = box2 & any_ & (Lf[..., 0] > 0.55) & (ch > 0.09) & ~skin2 & (Lf[..., 2] > 0.06)
    darkw = box2 & any_ & (Lf[..., 0] < 0.55) & ~skin2 & (Lf[..., 2] > 0.015)          # smear / bridge / soundhole
    cream = box2 & any_ & (Lf[..., 0] > 0.78) & (ch < 0.09) & ~skin2
    # plane fit on orange
    P = np.stack([xi[orange], yi[orange], zf[orange]], 1).astype(float)
    A = np.c_[P[:, 0], P[:, 1], np.ones(len(P))]
    cz, *_ = np.linalg.lstsq(A, P[:, 2], rcond=None)
    zp = cz[0] * xi + cz[1] * yi + cz[2]
    near = any_ & (np.abs(zf - zp) <= 2.5 * max(G.k, 0.8))
    # top outline: largest component of (orange | darkw | cream) near the plane, closed + filled
    m = (orange | darkw | cream) & near & ~nk['strip']
    m = ndi.binary_closing(m, iterations=2)
    lbl, n = ndi.label(m); sz = ndi.sum(m, lbl, range(1, n + 1)); top = lbl == (np.argmax(sz) + 1)
    top = ndi.binary_fill_holes(top) & near & ~skin2 & ~nk['strip']
    # everything near the plane inside the filled outline that isn't skin (the hand-boundary ring was missed before)
    fullt = ndi.binary_fill_holes(ndi.binary_closing(top | (skin2 & box2), iterations=3))
    top |= fullt & near & ~skin2 & ~nk['strip'] & box2
    # outline from the un-masked filled shape (so hand / neck don't create fake binding edges)
    full = ndi.binary_fill_holes(ndi.binary_closing(((orange | darkw | cream) & near) | top | (skin2 & box2), iterations=2))
    dedge = ndi.distance_transform_edt(full)
    # soundhole: darkest blob near the authored centre
    c0 = G.p(gs['sh_c']); r0 = gs['sh_r'] * G.k
    dk = top & (Lf[..., 0] < 0.3) & (np.hypot(xi - c0[0], yi - c0[1]) < 1.6 * r0)
    if dk.sum() > 10:
        c = np.array([xi[dk].mean(), yi[dk].mean()])
    else:
        c = c0
    r = r0
    ax, pp = nk['ax'], nk['pp']
    rel = np.stack([xi - c[0], yi - c[1]], -1); ta = rel @ ax; ua = rel @ pp
    d_sh = np.hypot(ta, ua)
    # base honey spruce with a subtle edge burst
    honey = np.array(gs['honey'], float); burst = np.array(gs['burst'], float)
    wb = np.clip(1 - dedge / (7 * G.k), 0, 1) ** 1.5
    col = honey[None, None] * (1 - wb[..., None]) + burst[None, None] * wb[..., None]
    rng = np.random.default_rng(4)
    grain = ndi.gaussian_filter(rng.standard_normal((X, Y)), (0.5, 0.5)) * 0.025
    col *= 1 + grain[..., None]
    # pickguard: teardrop hugging the soundhole on the treble side (perp side gs['pg_side'])
    sgn = gs['pg_side']
    pc = c + pp * sgn * (r + gs['pg_off'] * G.k) - ax * gs['pg_back'] * G.k
    rel2 = np.stack([xi - pc[0], yi - pc[1]], -1); tp = rel2 @ ax; up = rel2 @ pp
    pg = (tp / (gs['pg_a'] * G.k)) ** 2 + (up / (gs['pg_b'] * G.k)) ** 2 <= 1
    pg |= (np.hypot(ta, ua) <= r + gs['pg_off'] * G.k + 1.0 * G.k) & (ua * sgn > 0.2 * r) & (ta < 0.3 * r)
    pg &= d_sh > r + 1.6 * G.k
    tort = np.array(gs['pg_col'], float)
    mott = ndi.gaussian_filter(rng.standard_normal((X, Y)), 1.2 * G.k) * 0.5
    pgc = tort[None, None] * (1 + 0.35 * np.clip(mott, -1, 1)[..., None])
    col = np.where(pg[..., None], pgc, col)
    # rosette + soundhole
    ros = (d_sh > r) & (d_sh <= r + 1.6 * G.k)
    col[ros] = np.array([214, 190, 150.])
    col[(d_sh > r + 0.6 * G.k) & (d_sh <= r + 1.1 * G.k)] = np.array([80, 52, 36.])
    col[d_sh <= r] = np.array([22, 15, 12.])
    # bridge: dark bar across the strings + light saddle line
    bcen = c - ax * gs['br_dist'] * G.k
    relb = np.stack([xi - bcen[0], yi - bcen[1]], -1); tb = relb @ ax; ub = relb @ pp
    br = (np.abs(tb) <= gs['br_w'] * G.k / 2) & (np.abs(ub) <= gs['br_l'] * G.k / 2)
    col[br] = np.array([46, 29, 21.])
    col[br & (np.abs(tb - 0.15 * gs['br_w'] * G.k) <= 0.5)] = np.array([224, 214, 192.])
    # binding: thin, muted
    bind = top & (dedge <= 1.0)
    col[bind] = np.array(gs['binding'], float)
    import os
    if os.environ.get('GDBG'):
        from PIL import Image
        dbg = np.zeros((X, Y, 3), np.uint8); dbg[any_] = 60
        dbg[orange] = (230, 150, 60); dbg[darkw] = (90, 40, 20); dbg[cream] = (240, 240, 200); dbg[skin2 & box2] = (250, 200, 200)
        dbg[~near & any_ & box2] = (0, 0, 160)
        dbg[top] = dbg[top] // 2 + np.array([0, 100, 0], np.uint8)
        Image.fromarray(dbg.transpose(1, 0, 2)[::-1]).resize((X * 3, Y * 3), Image.NEAREST).save(os.environ['GDBG'])
    # apply: front-most voxels of top columns + the voxel just behind (so q34 shows no old colour at steps)
    zz = np.arange(Z)[None, None, :]
    m3 = top[..., None] & surf & (zz >= zf[..., None] - 1)
    idx = np.argwhere(m3)
    out = rgb.copy(); out[m3] = col[idx[:, 0], idx[:, 1]]
    # rim halo: cream voxels on the body sides just outside the top outline -> side wood
    rim = surf & box2[..., None] & ~m3 & (zz < zp[..., None] - 1.5) & (zz > zp[..., None] - 5 * G.k)
    Lr = np.zeros(occ.shape, np.float32); Lr[rim] = F.lab(rgb[rim])[:, 0]
    chr_ = np.zeros(occ.shape, np.float32); chr_[rim] = np.hypot(*F.lab(rgb[rim])[:, 1:].T)
    halo = rim & (Lr > 0.78) & (chr_ < 0.09)
    out[halo] = np.array(gs['side_col'], float)
    V['rgb'] = out.clip(0, 255).astype(np.uint8)
    V['painted'] = V.get('painted', np.zeros(occ.shape, bool)) | m3 | halo
    print('  top', int(m3.sum()), 'soundhole c', np.round(c, 1).tolist(), 'pickguard', int(pg.sum()), 'halo', int(halo.sum()))


SPEC = {
    'max': dict(end=(84, 300), nut=(174, 339), hw=5.5, depth=9, back=(198, 152, 98),
                head_box=((172, 328, 120), (232, 372, 260)), head_col=(206, 160, 104), head_white=0.72,
                pg_box=((60, 228, 0), (130, 312, 260)),
                hand_box=((140, 305, 0), (175, 350, 260)), finger_t=(66, 70.5, 75)),
    'charlie': dict(end=(94, 313), nut=(163, 339), hw=7.0, depth=9, back=(104, 60, 36),
                    head_box=((160, 326, 165), (215, 366, 260)), head_col=(72, 42, 28), head_white=0.9, head_specks=True,
                    body_box=((0, 236, 0), (132, 352, 260)), sh_c=(80, 308), sh_r=10.5,
                    honey=(226, 172, 102), burst=(176, 112, 60), binding=(196, 170, 132), side_col=(120, 70, 40),
                    pg_side=-1, pg_off=4.0, pg_back=3.0, pg_a=10.0, pg_b=6.5, pg_col=(74, 42, 26),
                    br_dist=40.0, br_w=4.0, br_l=18.0),
}


def guitar(char):
    def run(sp, G, V, raw):
        gs = SPEC[char]
        med = V.get('skin_med')
        if med is None:
            med = F.skin_median(sp, G, V['occ'], V['rgb'])
        print('guitar', char)
        nk = neck(sp, G, V, gs, med)
        if char == 'charlie':
            top_charlie(sp, G, V, gs, nk, med)
        if 'pg_box' in gs:
            despeck2d(sp, G, V, gs['pg_box'])
        if 'finger_t' in gs:
            fingers(sp, G, V, gs, nk, med)
        return V
    return run
