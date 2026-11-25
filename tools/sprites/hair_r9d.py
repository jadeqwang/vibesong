#!/usr/bin/env python3
"""r9d hair stage (imported by fix_r9d.py). Placements are sampled ONCE on the 520 grid (seeded) and carried to any H
through world units, so 390 and 520 get the same spikes / curls.

Max   : shave the puff (top 3, sides 2 voxels at 520), spikes on the crown / sides (cones along normal + flow), a fringe of
        pointed clumps hanging over the forehead (sheet: separated clumps, forehead visible between), strand sheen paint
        (black hair shows geometry only through highlights).
Charlie: lower back-hair slab trimmed to hug the nape (it stuck out sideways below the ears = the 'floating sideburn tufts'),
        hair darkened to near-black, curl clumps (2-3 overlapping noisy spheres along a short arc = a comma curl) over the
        exposed hair, denser along the cap edge, the nape and a short curly fringe under the brim.
"""
import numpy as np
from scipy import ndimage as ndi
import fix_r9d as F

R520 = None


def hair_masks(occ, rgb, y0, Lmax):
    surf = F.surface(occ)
    L = np.zeros(occ.shape, np.float32); L[surf] = F.lab(rgb[surf].astype(np.float64))[:, 0]
    hs = surf & (L < Lmax) & (L > 0); hs[:, :y0] = False
    return hs, surf


def normals(occ, sigma=2.0):
    d = F.sdf(occ)
    d = ndi.gaussian_filter(np.clip(d, -6, 6).astype(np.float32), sigma)
    g = np.stack(np.gradient(d), -1); g /= np.linalg.norm(g, axis=-1, keepdims=True) + 1e-6
    return g


def poisson(pts, spacing, rng):
    o = rng.permutation(len(pts)); keep = []
    grid = {}
    for i in o:
        p = pts[i]; key = tuple((p // spacing).astype(int))
        ok = True
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for j in grid.get((key[0] + dx, key[1] + dy, key[2] + dz), ()):
                        if np.sum((pts[j] - p) ** 2) < spacing ** 2: ok = False; break
                    if not ok: break
                if not ok: break
            if not ok: break
        if ok:
            keep.append(i); grid.setdefault(key, []).append(i)
    return np.array(keep, int)


def raster_cones(shape, cones, k):
    """cones: list of (base(3), dir unit(3), length, r0) in this grid's index coords (already scaled). Returns mask + t
    (0 at base .. 1 at tip) + ridge (distance-from-axis fraction)."""
    m = np.zeros(shape, bool); tt = np.zeros(shape, np.float32); rr = np.ones(shape, np.float32)
    for b, d, ln, r0 in cones:
        lo = np.floor(np.minimum(b, b + d * ln) - r0 - 1).astype(int); hi = np.ceil(np.maximum(b, b + d * ln) + r0 + 2).astype(int)
        lo = np.maximum(lo, 0); hi = np.minimum(hi, shape)
        if np.any(hi <= lo): continue
        g = np.stack(np.meshgrid(*[np.arange(lo[i], hi[i]) for i in range(3)], indexing='ij'), -1) + 0.0
        v = g - b; t = v @ d; perp = np.linalg.norm(v - t[..., None] * d, axis=-1)
        rad = r0 * np.clip(1 - t / ln, 0, 1) ** 0.85
        inside = (t >= -r0 * 0.5) & (t <= ln) & (perp <= np.maximum(rad, 0.45))
        sl = tuple(slice(lo[i], hi[i]) for i in range(3))
        m[sl] |= inside
        tt[sl] = np.where(inside, np.clip(t / ln, 0, 1), tt[sl]); rr[sl] = np.where(inside, perp / np.maximum(rad, 0.45), rr[sl])
    return m, tt, rr


def raster_blobs(shape, blobs, rng_seed=0):
    """blobs: list of (centre(3), radius, tone) -> mask + per-voxel tone + radial fraction; surfaces noise-displaced."""
    m = np.zeros(shape, bool); tone = np.zeros(shape, np.float32); rad = np.ones(shape, np.float32)
    rng = np.random.default_rng(rng_seed)
    for c, r, tn in blobs:
        lo = np.maximum(np.floor(c - r - 2).astype(int), 0); hi = np.minimum(np.ceil(c + r + 3).astype(int), shape)
        if np.any(hi <= lo): continue
        g = np.stack(np.meshgrid(*[np.arange(lo[i], hi[i]) for i in range(3)], indexing='ij'), -1) + 0.0
        dist = np.linalg.norm(g - c, axis=-1)
        noise = ndi.gaussian_filter(rng.standard_normal(dist.shape), 0.9) * 0.9
        inside = dist <= r + noise
        sl = tuple(slice(lo[i], hi[i]) for i in range(3))
        m[sl] |= inside
        tone[sl] = np.where(inside, tn, tone[sl]); rad[sl] = np.where(inside, np.minimum(rad[sl], dist / max(r, 0.5)), rad[sl])
    return m, tone, rad


def load520(char):
    z = F.load(F.EXP2 / char / 'vox/meshyrt_520_cleanface.npz')
    return z


# ---------------------------------------------------------------- Max
MAX = dict(y0=455, Lmax=0.36, shave_top=3.0, shave_side=2.0, top_y=503,
           spike_spacing=8.5, fringe_x=(70, 106), fringe_step=5.2, fringe_y=490, fringe_len=(7, 10), seed=11)


def place_max():
    z = load520('max'); occ, rgb = z['occ'], z['rgb']
    hs, surf = hair_masks(occ, rgb, MAX['y0'], MAX['Lmax'])
    N = normals(occ)
    rng = np.random.default_rng(MAX['seed'])
    pts = np.argwhere(hs).astype(float)
    n = N[hs]
    # crown / sides / back spikes: not on the front fringe zone (z far forward & low)
    zf = pts[:, 2].max()
    okp = ~((pts[:, 2] > zf - 14) & (pts[:, 1] < 500))
    okp &= pts[:, 1] > 470
    sel = np.where(okp)[0]
    keep = sel[poisson(pts[sel], MAX['spike_spacing'], rng)]
    cones = []
    for i in keep:
        p, nn = pts[i], n[i]
        up = np.array([0, 1.0, 0]); back = np.array([0, 0, -1.0])
        def tang(v):
            v = v - (v @ nn) * nn; return v / (np.linalg.norm(v) + 1e-6)
        # clumps lie ALONG the hair flow (mostly tangent), lifting off a little: reads as layered spiky clumps,
        # not a sea urchin (normal-pointing spikes did)
        if nn[1] > 0.45:      # top: flow back (and outward from the crown parting)
            fl = tang(back + 0.6 * np.array([np.sign(p[0] - 88) * 0.5, 0, 0]))
            d = fl + 0.45 * nn + 0.12 * rng.standard_normal(3); ln = rng.uniform(6.0, 9.0); r0 = rng.uniform(2.8, 3.6)
        else:                 # sides/back: flow down
            d = tang(-up) + 0.35 * nn + 0.12 * rng.standard_normal(3); ln = rng.uniform(4.0, 6.5); r0 = rng.uniform(2.4, 3.0)
        d /= np.linalg.norm(d)
        cones.append((p - 1.8 * nn, d, ln, r0))
    # fringe: clumps over the forehead. base on the hair just above the hairline, lying on the forehead surface
    fr = []
    xs = np.arange(MAX['fringe_x'][0], MAX['fringe_x'][1] + 0.1, MAX['fringe_step'])
    for i, x in enumerate(xs):
        x = x + rng.uniform(-1, 1); xi = int(round(x))
        col = occ[xi, MAX['fringe_y'] - 6:MAX['fringe_y'] + 4]
        zs = [np.where(c)[0].max() if c.any() else 0 for c in col]
        zb = max(zs) + 0.5
        # hairline: lowest hair y at this x on the front surface
        b = np.array([x, MAX['fringe_y'] + 2.0, zb - 1.0])
        sideways = (x - 88) / 20.0
        d = np.array([0.25 * sideways + rng.uniform(-0.15, 0.15), -1.0, 0.18]); d /= np.linalg.norm(d)
        ln = rng.uniform(*MAX['fringe_len']) * (1 - 0.35 * abs(sideways)); r0 = rng.uniform(2.3, 3.0)
        fr.append((b, d, ln, r0))
    return cones, fr


def hair_max(sp, G, V, raw):
    occ, rgb = V['occ'], V['rgb'].astype(np.float64)
    k = G.k
    hs, surf = hair_masks(occ, V['rgb'], int(G.p((0, MAX['y0']))[1]), MAX['Lmax'])
    # hair solid = occupied voxels within 4 of the hair surface and not near skin
    skin = V.get('skin', np.zeros_like(occ))
    dh = ndi.distance_transform_edt(~hs); ds = ndi.distance_transform_edt(~(F.surface(occ) & ~hs))
    hsol = occ & (dh <= 4 * k) & (ds > 1.0)
    # shave: voxels of the hair solid within `shave` of the background
    db = ndi.distance_transform_edt(occ)
    yy = np.arange(occ.shape[1])[None, :, None]
    shave = np.where(yy > G.p((0, MAX['top_y']))[1], MAX['shave_top'], MAX['shave_side']) * k
    # fringe zone (front, low) not shaved
    zz = np.arange(occ.shape[2])[None, None, :]
    zf = np.argwhere(hs)[:, 2].max()
    front = (zz > zf - 12 * k) & (yy < G.p((0, 500))[1])
    rem = hsol & (db <= shave) & ~front
    occ2 = occ & ~rem
    occ2 = ndi.binary_opening(occ2, iterations=1) | (occ2 & ~hsol)
    cones, fr = place_max()
    tr = lambda c: [(G.p(b), d, ln * k, r0 * k) for b, d, ln, r0 in c]
    cm, ct, cr = raster_cones(occ.shape, tr(cones), k)
    fm, ftt, frr = raster_cones(occ.shape, tr(fr), k)
    add = (cm | fm) & ~occ2
    occ3 = occ2 | cm | fm
    # colour: hair base + sheen. Base near-black (a touch lifted so shading reads), sheen on spike ridges + radial streaks
    base = np.array([18, 18, 20.]); sheen = np.array([58, 60, 68.])
    out = rgb.copy()
    feat = F.keep_mask(sp, G, occ.shape, zmin=int(G.p(sp['face_c'])[2] - 14 * k))   # eyes / brows / mouth stay natural
    hsol3 = ((hsol & occ3) | cm | fm) & ~feat
    # streak pattern: azimuth about the crown axis + noise, along the flow
    xi, yi, zi = np.indices(occ.shape)
    cx, cy, cz = G.p((88, 500, 52))
    phi = np.arctan2(zi - cz, xi - cx)
    rng = np.random.default_rng(3)
    nz = ndi.gaussian_filter(rng.standard_normal(occ.shape).astype(np.float32), 2.0 * k) * 6
    st = 0.5 + 0.5 * np.sin(phi * 22 + nz + (yi - cy) * 0.15 / k)
    st = np.clip((st - 0.55) / 0.3, 0, 1)
    w = np.zeros(occ.shape, np.float32)
    w[hsol3] = 0.32 * st[hsol3]
    sp_ridge = (cm | fm) & ((cr < 0.45) | (frr < 0.45))
    tsp = np.where(fm, ftt, ct)
    w[sp_ridge] = np.maximum(w[sp_ridge], 0.55 * (1 - 0.5 * tsp[sp_ridge]))
    w[(cm | fm) & ~sp_ridge] = np.minimum(w[(cm | fm) & ~sp_ridge], 0.15)
    col = base[None] * (1 - w[hsol3][:, None]) + sheen[None] * w[hsol3][:, None]
    out[hsol3] = col
    out[~occ3] = 0
    V['occ'] = occ3; V['rgb'] = out.clip(0, 255).astype(np.uint8)
    print('hair max: shaved', int(rem.sum()), 'spikes', len(cones), 'fringe', len(fr), 'added', int(add.sum()))
    return V


# ---------------------------------------------------------------- Charlie
CH = dict(y0=447, Lmax=0.34, trim_y=470, trim_d=5.5, spacing=4.6, seed=7, cap_L=0.6,
          base=(26, 20, 17), hi=(96, 72, 56), face_c=(107, 470, 78))


def charlie_trim(occ, rgb, Gp, k, skin_surf):
    hs, surf = hair_masks(occ, rgb, int(Gp((0, CH['y0']))[1]), CH['Lmax'])
    dh = ndi.distance_transform_edt(~hs)
    hsol = occ & (dh <= 6 * k)
    nonhair = F.surface(occ) & ~hs
    # distance to skin (neck / ear / face) surface
    dsk = ndi.distance_transform_edt(~skin_surf)
    yy = np.arange(occ.shape[1])[None, :, None]
    low = yy < Gp((0, CH['trim_y']))[1]
    rem = hsol & low & (dsk > CH['trim_d'] * k) & ~nonhair
    rem &= ndi.distance_transform_edt(~(nonhair & ~low)) > 1.5 * k    # leave anything touching shirt/cap
    return rem, hs


def place_charlie():
    z = load520('charlie'); occ, rgb = z['occ'], z['rgb']
    G = F.Grid(z, z)
    med = F.skin_median(F.SPEC['charlie'], G, occ, rgb)
    sk = F.skin_mask(F.SPEC['charlie'], G, occ, rgb, med)
    rem, hs = charlie_trim(occ, rgb, G.p, 1.0, sk)
    occ2 = occ & ~rem
    hs2, surf = hair_masks(occ2, rgb * occ2[..., None], CH['y0'], CH['Lmax'])
    N = normals(occ2)
    rng = np.random.default_rng(CH['seed'])
    pts = np.argwhere(hs2).astype(float); n = N[hs2]
    # skip hair hidden right under the cap (normal pointing up into the cap) and anything over the face
    fc = np.array(CH['face_c'], float)
    ok = n[:, 1] < 0.6
    ok &= ~((pts[:, 2] > fc[2] - 18) & (pts[:, 1] < 492) & (np.abs(pts[:, 0] - fc[0]) < 20))
    sel = np.where(ok)[0]
    keep = sel[poisson(pts[sel], CH['spacing'], rng)]
    blobs = []
    for i in keep:
        p, nn = pts[i], n[i]
        t = np.cross(nn, [0, 1.0, 0]); t = t / (np.linalg.norm(t) + 1e-6)
        if rng.random() < 0.5: t = -t
        down = np.array([0, -1.0, 0])
        r = rng.uniform(1.9, 2.7); tone = rng.uniform(-0.12, 0.12)
        c0 = p + nn * (r * 0.45)
        # comma curl: 3 spheres along an arc that hooks down/out
        ang = rng.uniform(0.7, 1.2)
        for j, s in enumerate((0.0, 1.0, 1.8)):
            off = t * np.sin(ang * s) * r * 1.1 + down * (1 - np.cos(ang * s)) * r * 1.3 + nn * 0.3 * s
            blobs.append((c0 + off, r * (1 - 0.18 * j), tone + 0.08 * j))
    # curly fringe under the brim: a row of hanging curls on the forehead edge
    fy = 490
    for x in np.arange(93, 123, 5.0):
        x += rng.uniform(-0.8, 0.8); xi = int(round(x))
        col = occ2[xi, fy - 2:fy + 3]
        if not col.any(): continue
        zb = max(np.where(c)[0].max() if c.any() else 0 for c in col)
        r = rng.uniform(1.8, 2.4)
        for j, s in enumerate((0.0, 1.0)):
            blobs.append((np.array([x + rng.uniform(-1, 1) * s, fy - 0.3 - 1.2 * s, zb + 0.2 - 0.6 * s]), r * (1 - 0.15 * j), rng.uniform(-0.1, 0.1)))
    # nape: two rows of hanging curls behind the neck
    return blobs


def hair_charlie(sp, G, V, raw):
    occ, rgb = V['occ'], V['rgb'].astype(np.float64)
    k = G.k
    sk = V.get('skin')
    if sk is None:
        med = F.skin_median(sp, G, occ, V['rgb']); sk = F.skin_mask(sp, G, occ, V['rgb'], med)
    rem, hs = charlie_trim(occ, V['rgb'], G.p, k, sk)
    occ2 = occ & ~rem
    blobs = place_charlie()
    bl = [(G.p(c), r * k, t) for c, r, t in blobs]
    bm, bt, br = raster_blobs(occ.shape, bl)
    # never cover the face skin / ears in front of the ear line, never poke through the cap
    surf0 = F.surface(occ)
    L = np.zeros(occ.shape, np.float32); L[surf0] = F.lab(V['rgb'][surf0].astype(np.float64))[:, 0]
    cap = surf0 & (L > CH['cap_L']) & ~sk
    bm &= ndi.distance_transform_edt(~sk) > 1.2 * k
    bm &= ~(occ2 & ~ndi.binary_dilation(hs, iterations=2))   # inside non-hair solid: leave as is
    yy = np.arange(occ.shape[1])[None, :, None]; zz = np.arange(occ.shape[2])[None, None, :]; xx = np.arange(occ.shape[0])[:, None, None]
    fc = G.p(CH['face_c'])
    bm &= ~((yy < G.p((0, 485))[1]) & (zz > fc[2] - 18 * k) & (np.abs(xx - fc[0]) < 19 * k))   # nothing over the eyes
    occ3 = occ2 | bm
    out = rgb.copy()
    # darken existing hair to near-black brown, keep its own variation (x0.55 L-ish)
    feat = F.keep_mask(sp, G, occ.shape, zmin=int(G.p(sp['face_c'])[2] - 14 * k))   # eyes / brows / mouth stay natural
    hsol = occ3 & (ndi.distance_transform_edt(~hs) <= 5 * k) & ~cap & ~sk & ~feat
    base = np.array(CH['base'], float); hi = np.array(CH['hi'], float)
    old = rgb[hsol]
    lum = old.mean(1, keepdims=True) / 45.0
    out[hsol] = base * np.clip(0.75 + 0.35 * lum, 0.6, 1.3)
    # curls: tone + rim light on the outer half of each blob
    N = normals(occ3, 1.2 * k)
    lit = np.clip(N[..., 1] * 0.6 + N[..., 2] * 0.35 - N[..., 0] * 0.25, 0, 1)
    wv = np.clip((0.38 + bt) * (0.25 + 0.95 * lit), 0, 0.8) * np.clip((br - 0.35) / 0.5, 0, 1)
    m = bm
    out[m] = base * (1 - wv[m][:, None]) + hi * wv[m][:, None]
    out[~occ3] = 0
    V['occ'] = occ3; V['rgb'] = out.clip(0, 255).astype(np.uint8)
    print('hair charlie: trimmed', int(rem.sum()), 'blobs', len(blobs), 'added', int((bm & ~occ2).sum()))
    return V
