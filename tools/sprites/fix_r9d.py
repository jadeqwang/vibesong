#!/usr/bin/env python3
"""r9d: overnight fixes on the r9c exp2 Meshy-retexture voxel figures (Max, Charlie). Colour + gentle local geometry only;
the natural Meshy eyes are never repainted (Jade: painted eyes read uncanny).

  fix_r9d.py <char> <H> <out.npz> [--stages skin,sculpt,hair,guitar,warm,sclera] [--debug dir]

Inputs per H: r9c/exp2/<char>/vox/meshyrt_<H>_raw.npz (colour source) + meshyrt_<H>_cleanface.npz (occupancy + body palette).
Landmarks are authored in the 520 grid (index coords, read off r9d/work_mc/map_<char>_*.png) and carried to any H through
world units (both grids come from the same mesh, so world coords match).
Frame (mesh2vox): +y up, +z facing, +x = character's LEFT (image-right in a front view). Arrays [x, y, z].

Stages
  skin    skin voxels (OKLab distance to the face skin median, outside guitar / cap boxes) get the RAW colour smoothed along
          the surface (removes the clean-palette colour bands on neck / arms and the face-band seam under the chin);
          isolated dark specks on skin (outside eye / brow / mouth / nostril keep-outs) are replaced. Face features stay raw.
  sculpt  nose: per-column front-depth protrusion over a grey-opened baseline is scaled by alpha inside a feathered
          ellipse (smaller, lower nose; bridge included). Other ops on a cropped SDF with 3D gaussian weights:
          'smooth' (blend toward a closed + gaussian-smoothed SDF), 'offset' (add/remove material).
          New / newly exposed surface voxels take the colour of the nearest old surface voxel (skin only near the face).
  hair    per-character (see HAIR_*).
  guitar  per-character fretboard / headstock / top repaint (see GUITAR_*).
  warm    skin OKLab shift toward the cast target (Max 520 face median; Charlie only).
  sclera  eye-band near-white voxels that read grey get a small lift toward white (no new shapes).
"""
import argparse, json, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mesh2vox as M  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
EXP2 = ROOT / 'engine/out/review/chars3d_r7/r9c/exp2'


# ------------------------------------------------------------------ colour
def lab(c):
    return M.srgb2oklab(np.asarray(c, np.float64).reshape(-1, 3)).reshape(np.shape(c))


def oklab2srgb(L):
    L = np.asarray(L, np.float64); sh = L.shape; L = L.reshape(-1, 3)
    l_ = L[:, 0] + 0.3963377774 * L[:, 1] + 0.2158037573 * L[:, 2]
    m_ = L[:, 0] - 0.1055613458 * L[:, 1] - 0.0638541728 * L[:, 2]
    s_ = L[:, 0] - 0.0894841775 * L[:, 1] - 1.2914855480 * L[:, 2]
    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
    r = 4.0767416621 * l - 3.3077085835 * m + 0.2309699292 * s
    g = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
    b = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s
    c = np.stack([r, g, b], 1).clip(0, 1)
    c = np.where(c <= 0.0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - 0.055)
    return (c * 255).reshape(sh)


def check_lab():
    c = np.array([[200, 150, 120], [20, 30, 40]], float)
    assert np.abs(oklab2srgb(lab(c)) - c).max() < 0.5


# ------------------------------------------------------------------ frame helpers
class Grid:
    def __init__(self, z, ref):
        self.s = float(z['voxel_size']); self.o = np.asarray(z['origin'], float)
        self.s0 = float(ref['voxel_size']); self.o0 = np.asarray(ref['origin'], float)
        self.k = self.s0 / self.s            # 520 voxels -> this grid's voxels

    def p(self, c):
        """520 index coords -> this grid's index coords."""
        c = np.asarray(c, float)
        return ((c + 0.5) * self.s0 + self.o0[:len(c)] - self.o[:len(c)]) / self.s - 0.5


def g3(shape, off, c, sg):
    """3D gaussian weight on a crop starting at index offset `off`."""
    ax = [np.exp(-0.5 * ((np.arange(n) + off[i] - c[i]) / sg[i]) ** 2) for i, n in enumerate(shape)]
    return ax[0][:, None, None] * ax[1][None, :, None] * ax[2][None, None, :]


def sdf(occ):
    return ndi.distance_transform_edt(~occ) - ndi.distance_transform_edt(occ) + 0.0


def surface(occ):
    return occ & ~ndi.binary_erosion(occ)


def surf_smooth(rgb, mask, sigma, valid=None):
    """Gaussian smoothing of colours over the voxels in `mask` only (normalised), OKLab."""
    L = np.zeros(rgb.shape, np.float32); L[mask] = lab(rgb[mask].astype(np.float64))
    w = ndi.gaussian_filter(mask.astype(np.float32), sigma)
    out = np.stack([ndi.gaussian_filter(L[..., i], sigma) for i in range(3)], -1) / np.maximum(w, 1e-4)[..., None]
    return out


# ------------------------------------------------------------------ specs (520 index coords)
SPEC = {
    'max': dict(
        face_c=(88, 466, 80), face_r=(20, 22),          # x, y, z of the face centre; rx, ry (skin median sample)
        keep=[  # (x, y, rx, ry): raw features never smoothed / despecked (eyes, brows, mouth, nostrils)
            (76, 473, 8, 4), (100, 473, 8, 4), (76, 479, 9, 3), (100, 479, 9, 3), (88, 454, 9, 3), (88, 461, 5, 2.5)],
        face_band=(447, 488),                           # y range of the raw face band (front half)
        skin_box=((50, 395, 0), (128, 500, 180)),       # head + neck (+ V of the chest) only
        nose=dict(c=(88, 464), r=(7.5, 12.0), alpha=0.5, open=15, ymin=458.5),
        ops=[],
        boxes_not_skin=[],                              # filled per character below (guitar etc.)
    ),
    'charlie': dict(
        face_c=(107, 465, 78), face_r=(20, 22),
        keep=[(95, 476, 8, 4), (119, 476, 8, 4), (95, 482, 9, 3), (119, 482, 9, 3), (107, 456, 8, 3.0), (107, 463, 5, 2.5)],
        soft=[(96, 459, 7, 6), (118, 459, 7, 6)],
        face_band=(445, 490),
        skin_box=((70, 415, 0), (146, 492, 221)),
        warm_exclude=[((60, 486, 0), (160, 530, 221))],   # cap
        nose=dict(c=(107, 467), r=(7.5, 12.0), alpha=0.5, open=15, ymin=460.5),
        ops=[   # 19 not 30: fuller cheeks, rounder jaw corners + jaw line, slightly shorter / softer chin
            dict(op='offset', c=(94, 460, 70), s=(5, 6, 6), a=2.0), dict(op='offset', c=(120, 460, 68), s=(5, 6, 6), a=2.0),
            dict(op='smooth', c=(91, 446, 55), s=(5, 5, 8), sigma=2.5, close=2.5), dict(op='smooth', c=(123, 446, 55), s=(5, 5, 8), sigma=2.5, close=2.5),
            dict(op='smooth', c=(107, 445, 70), s=(9, 4, 8), sigma=2.0, close=2.0),
            dict(op='offset', c=(92, 452, 64), s=(4, 6, 6), a=1.5), dict(op='offset', c=(122, 452, 62), s=(4, 6, 6), a=1.5),
            dict(op='offset', c=(107, 443, 72), s=(6, 2.5, 8), a=-1.8)],
        boxes_not_skin=[],
    ),
}


def load(p):
    z = np.load(p)
    return {k: z[k] for k in z.files}


# ------------------------------------------------------------------ stages
def skin_median(sp, G, occ, rgb):
    cx, cy, cz = G.p(sp['face_c']); rx, ry = sp['face_r'][0] * G.k, sp['face_r'][1] * G.k
    X, Y, Z = occ.shape
    xi, yi = np.meshgrid(np.arange(X), np.arange(Y), indexing='ij')
    any_ = occ.any(2); zf = Z - 1 - np.argmax(occ[:, :, ::-1], 2)
    m = any_ & (((xi - cx) / rx) ** 2 + ((yi - cy) / ry) ** 2 < 1)
    c = rgb[xi[m], yi[m], zf[m]].astype(np.float64)
    Lc = lab(c)
    keep = np.ones(len(c), bool)
    for kx, ky, krx, kry in sp['keep']:
        px, py = G.p((kx, ky)); keep &= ((xi[m] - px) / (krx * G.k)) ** 2 + ((yi[m] - py) / (kry * G.k)) ** 2 > 1
    Lc = Lc[keep & (Lc[:, 0] > 0.6)]
    return np.median(Lc, 0)


def keep_mask(sp, G, shape, zmin=None):
    X, Y, Z = shape
    xi, yi = np.meshgrid(np.arange(X), np.arange(Y), indexing='ij')
    m2 = np.zeros((X, Y), bool)
    for kx, ky, krx, kry in sp['keep']:
        px, py = G.p((kx, ky)); m2 |= ((xi - px) / (krx * G.k)) ** 2 + ((yi - py) / (kry * G.k)) ** 2 <= 1
    m = np.repeat(m2[:, :, None], Z, 2)
    if zmin is not None:
        m &= (np.arange(Z) >= zmin)[None, None]
    return m


def box_mask(G, shape, b):
    lo = np.floor(G.p(b[0])).astype(int); hi = np.ceil(G.p(b[1])).astype(int)
    m = np.zeros(shape, bool)
    m[max(lo[0], 0):hi[0], max(lo[1], 0):hi[1], max(lo[2], 0):hi[2]] = True
    return m


def skin_mask(sp, G, occ, rgb, med, tol=(0.16, 0.032)):
    """Head + neck skin only (sp['skin_box']), colour near the face median (chroma test tight: white shirt / beige cap
    are low-chroma), and only the 26-connected component(s) holding the face centre."""
    surf = surface(occ) & box_mask(G, occ.shape, sp['skin_box'])
    L = np.zeros(rgb.shape, np.float32); L[surf] = lab(rgb[surf].astype(np.float64))
    dL = np.abs(L[..., 0] - med[0]); dc = np.hypot(L[..., 1] - med[1], L[..., 2] - med[2])
    ch = np.hypot(L[..., 1], L[..., 2])
    m = surf & (dL < tol[0]) & (dc < tol[1]) & (ch > 0.6 * np.hypot(med[1], med[2]))
    for b in sp['boxes_not_skin']:
        m &= ~box_mask(G, occ.shape, b)
    lbl, n = ndi.label(m, np.ones((3, 3, 3)))
    if n > 1:
        sz = ndi.sum(m, lbl, range(1, n + 1))
        keep = [j + 1 for j in range(n) if sz[j] >= 0.08 * sz.max()]
        m = np.isin(lbl, keep)
    return m


def stage_skin(sp, G, V, raw, dbg):
    occ, rgb = V['occ'], V['rgb'].astype(np.float64)
    # raw colour for every voxel of the (cleaned) occupancy: nearest raw-occupied voxel
    ind = ndi.distance_transform_edt(~raw['occ'], return_distances=False, return_indices=True)
    rr = raw['rgb'][ind[0], ind[1], ind[2]].astype(np.float64)
    med = skin_median(sp, G, occ, rr)
    sk = skin_mask(sp, G, occ, rr, med)
    # grow a little (skin voxels whose colour drifted, e.g. under-jaw shadow) but only through surface voxels
    sm = surf_smooth(rr, sk, 1.1 * G.k)
    Lr = np.zeros(rgb.shape, np.float32); Lr[sk] = lab(rr[sk])
    # speck: a skin voxel much darker than its smoothed neighbourhood
    dark = sk & (sm[..., 0] - Lr[..., 0] > 0.06)
    cz = G.p(sp['face_c'])[2]
    keep = keep_mask(sp, G, occ.shape, zmin=int(cz - 12 * G.k))
    # face band (front half): raw colour kept (natural eyes, brows, lips, Meshy shading); elsewhere smoothed raw
    y0, y1 = G.p((0, sp['face_band'][0]))[1], G.p((0, sp['face_band'][1]))[1]
    yy = np.arange(occ.shape[1])[None, :, None]
    zz = np.arange(occ.shape[2])[None, None, :]
    # feathered blend 0 (smoothed) .. 1 (raw) across the band edges -> no seam
    f = np.clip(np.minimum(yy - y0, y1 - yy) / (5 * G.k), 0, 1) * np.clip((zz - (cz - 16 * G.k)) / (6 * G.k), 0, 1)
    f = np.broadcast_to(f, occ.shape)
    # enclosed specks: non-skin surface voxels (too dark for the skin test, e.g. painted mouth-corner dots / moles) mostly
    # surrounded by skin, outside the feature keep-outs -> skin (2 passes for 2-voxel specks)
    surf = surface(occ) & box_mask(G, occ.shape, sp['skin_box'])
    enc_all = np.zeros(occ.shape, bool)
    for _ in range(2):
        nb_s = ndi.uniform_filter(sk.astype(np.float32), 3, mode='constant') * 27
        nb_a = ndi.uniform_filter(surf.astype(np.float32), 3, mode='constant') * 27
        enc = surf & ~sk & ~keep & (nb_s >= 0.6 * nb_a)
        if not enc.any(): break
        sk = sk | enc; enc_all |= enc
        sm = surf_smooth(rr, sk & ~enc_all, 1.1 * G.k)
        Lr[enc] = sm[enc]
    dark = dark | enc_all
    out = rgb.copy()
    L_s = sm[sk]; L_r = Lr[sk].astype(np.float64)
    fr = np.where(keep[sk], 1.0, f[sk] * 0.75)          # face band: 75% raw, 25% smoothed (softens skin noise)
    if sp.get('soft'):                                  # baked hollow-cheek / fold shading: mostly smoothed colour
        so = keep_mask(dict(keep=sp['soft']), G, occ.shape, zmin=int(cz - 12 * G.k))
        fr = np.where(so[sk] & ~keep[sk], fr * 0.3, fr)
    fr = np.where(dark[sk] & ~keep[sk], 0.0, fr)        # specks -> smoothed
    out[sk] = oklab2srgb(fr[:, None] * L_r + (1 - fr[:, None]) * L_s)
    V['rgb'] = out.clip(0, 255).astype(np.uint8)
    V['skin'] = sk; V['skin_med'] = med
    print('skin: voxels', int(sk.sum()), 'specks', int((dark & ~keep).sum()), 'enclosed', int(enc_all.sum()), 'median OKLab', np.round(med, 4).tolist())
    return V


def sculpt_nose(sp, G, V):
    n = sp['nose']
    occ = V['occ']; X, Y, Z = occ.shape
    cx, cy = G.p(n['c']); rx, ry = n['r'][0] * G.k, n['r'][1] * G.k
    x0, x1 = int(cx - 2.2 * rx), int(cx + 2.2 * rx) + 1; y0, y1 = int(cy - 2.0 * ry), int(cy + 2.0 * ry) + 1
    sub = occ[x0:x1, y0:y1]
    any_ = sub.any(2); zf = np.where(any_, Z - 1 - np.argmax(sub[:, :, ::-1], 2), 0).astype(np.float64)
    r = max(1, int(round(n['open'] * G.k / 2)))
    fp = np.hypot(*np.meshgrid(np.arange(-r, r + 1), np.arange(-r, r + 1), indexing='ij')) <= r
    base = ndi.grey_opening(zf, footprint=fp)
    base = ndi.gaussian_filter(base, 1.0 * G.k)
    base = np.minimum(base, zf)
    xi, yi = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1), indexing='ij')
    e = np.hypot((xi - cx) / rx, (yi - cy) / ry)
    w = np.clip((1.25 - e) / 0.5, 0, 1); w = w * w * (3 - 2 * w)
    if 'ymin' in n:                                   # never below the nose base (upper lip stays)
        w = w * np.clip((yi - G.p((0, n['ymin']))[1]) / (1.5 * G.k) + 0.5, 0, 1)
    a = 1 - (1 - n['alpha']) * w
    znew = base + a * (zf - base)
    cut = np.arange(Z)[None, None, :] > np.floor(znew + 0.5)[..., None]
    rem = sub & cut & (w[..., None] > 0)
    sub2 = sub & ~rem
    occ2 = occ.copy(); occ2[x0:x1, y0:y1] = sub2
    print('nose: removed', int(rem.sum()), 'max protrusion before/after', float(((zf - base) * (w > 0.5)).max()), float(((znew - base) * (w > 0.5)).max()))
    return occ2


def sculpt_ops(sp, G, occ):
    if not sp['ops']:
        return occ
    X, Y, Z = occ.shape
    cs = np.array([G.p(op['c']) for op in sp['ops']]); ss = np.array([op['s'] for op in sp['ops']]) * G.k
    lo = np.maximum(np.floor((cs - 3 * ss).min(0)).astype(int) - 6, 0)
    hi = np.minimum(np.ceil((cs + 3 * ss).max(0)).astype(int) + 6, [X, Y, Z])
    sl = tuple(slice(lo[i], hi[i]) for i in range(3))
    o = occ[sl]; d = sdf(o); dn = d.copy()
    for op, c, s in zip(sp['ops'], cs, ss):
        w = g3(o.shape, lo, c, s)
        if op['op'] == 'smooth':
            sh = d < 0
            if op.get('close', 0) > 0:
                rc = op['close'] * G.k
                sh = ndi.distance_transform_edt(ndi.distance_transform_edt(~sh) <= rc) > rc
            ds = ndi.gaussian_filter(sdf(sh), op['sigma'] * G.k)
            dn = dn + op.get('amt', 1.0) * w * (ds - d)
        elif op['op'] == 'offset':
            dn = dn - op['a'] * G.k * w
    o2 = ndi.binary_fill_holes(dn < 0)
    lbl, nl = ndi.label(o2)
    if nl > 1:
        sz = ndi.sum(o2, lbl, range(1, nl + 1)); o2 = lbl == (np.argmax(sz) + 1) if sz.max() > 0.98 * o2.sum() else o2
    occ2 = occ.copy(); occ2[sl] = o2
    print('ops: added', int((o2 & ~o).sum()), 'removed', int((o & ~o2).sum()))
    return occ2


def recolour_new(V, occ_new, src_mask=None):
    """Voxels newly on the surface (added, or exposed by a cut) take the colour of the nearest OLD surface voxel."""
    occ = V['occ']; rgb = V['rgb']
    so = surface(occ) if src_mask is None else src_mask
    sn = surface(occ_new)
    new = sn & ~surface(occ) | (occ_new & ~occ)
    ind = ndi.distance_transform_edt(~so, return_distances=False, return_indices=True)
    out = rgb.copy()
    out[new] = rgb[ind[0][new], ind[1][new], ind[2][new]]
    out[~occ_new] = 0
    V['occ'] = occ_new; V['rgb'] = out
    return int(new.sum())


def stage_sculpt(sp, G, V):
    occ1 = sculpt_nose(sp, G, V)
    occ2 = sculpt_ops(sp, G, occ1)
    skin = V.get('skin')
    n = recolour_new(V, occ2, None if skin is None else (skin & surface(V['occ'])))
    # smooth the colour of the touched skin once more so cut edges don't show
    print('sculpt: recoloured', n)
    return V


def stage_warm(sp, G, V, target_rgb, amount):
    """Whole-body skin (head, neck, arms, hands) shifted in OKLab toward the cast target (Max's front face median).
    Skin = loose skin colour test + only LARGE connected components (pale specks / cap / guitar binding are small or
    excluded by box)."""
    occ, rgb = V['occ'], V['rgb']
    med = skin_median(sp, G, occ, rgb)
    surf = surface(occ)
    L = np.zeros(occ.shape + (3,), np.float32); L[surf] = lab(rgb[surf].astype(np.float64))
    m = surf & (np.abs(L[..., 0] - med[0]) < 0.2) & (np.hypot(L[..., 1] - med[1], L[..., 2] - med[2]) < 0.045)
    for b in sp.get('warm_exclude', []):
        m &= ~box_mask(G, occ.shape, b)
    if 'painted' in V:
        m &= ~ndi.binary_dilation(V['painted'], iterations=1)
    lbl, n = ndi.label(m, np.ones((3, 3, 3)))
    sz = ndi.sum(m, lbl, range(1, n + 1))
    m = np.isin(lbl, 1 + np.flatnonzero(sz >= 300 * G.k ** 2))
    tgt = lab(np.array(target_rgb, float))
    dl = (tgt - med) * amount
    V['rgb'][m] = oklab2srgb(L[m].astype(np.float64) + dl).clip(0, 255).astype(np.uint8)
    V['warm_mask'] = m
    print('warm: voxels', int(m.sum()), 'median', np.round(med, 4).tolist(), '-> target', np.round(tgt, 4).tolist(), 'shift', np.round(dl, 4).tolist())
    return V


def stage_sclera(sp, G, V, raw, lift=0.05):
    """Eye whites that read grey: inside the two eye keep-outs only, light low-chroma voxels get a small lift toward white
    (L + lift, chroma x0.6). No new shapes, no iris change (Jade: painted eyes read uncanny)."""
    occ, rgb = V['occ'], V['rgb']
    eyes = keep_mask(dict(keep=sp['keep'][:2]), G, occ.shape, zmin=int(G.p(sp['face_c'])[2] - 8 * G.k))
    m = eyes & surface(occ)
    L = lab(rgb[m].astype(np.float64))
    w = (L[:, 0] > 0.72) & (np.hypot(L[:, 1], L[:, 2]) < 0.035)
    L2 = L[w].copy(); L2[:, 0] = np.minimum(L2[:, 0] + lift, 0.95); L2[:, 1:] *= 0.6
    idx = np.argwhere(m)[w]
    rgb[tuple(idx.T)] = oklab2srgb(L2).clip(0, 255).astype(np.uint8)
    print('sclera: lifted', int(w.sum()))
    return V


STAGES = {}
CAST_SKIN = (250, 218, 192)      # #fadac0 = Max meshyrt_520_cleanface front-visible face median (shared with the Jade agent)


def _reg():
    import hair_r9d as HR
    STAGES[('max', 'hair')] = HR.hair_max
    STAGES[('charlie', 'hair')] = HR.hair_charlie
    import guitar_r9d as GR
    STAGES[('max', 'guitar')] = GR.guitar('max')
    STAGES[('charlie', 'guitar')] = GR.guitar('charlie')


def main():
    check_lab(); _reg()
    ap = argparse.ArgumentParser()
    ap.add_argument('char'); ap.add_argument('H', type=int); ap.add_argument('out')
    ap.add_argument('--stages', default='skin,sculpt,hair,guitar,warm,sclera')
    ap.add_argument('--set', nargs='*', default=[])
    a = ap.parse_args()
    sp = SPEC[a.char]
    for kv in a.set:
        k, v = kv.split('='); sp[k] = json.loads(v)
    clean = load(EXP2 / a.char / f'vox/meshyrt_{a.H}_cleanface.npz')
    raw = load(EXP2 / a.char / f'vox/meshyrt_{a.H}_raw.npz')
    ref = load(EXP2 / a.char / 'vox/meshyrt_520_cleanface.npz')
    G = Grid(clean, ref)
    V = dict(occ=clean['occ'].copy(), rgb=clean['rgb'].copy())
    st = a.stages.split(',')
    if 'skin' in st: stage_skin(sp, G, V, raw, None)
    if 'sculpt' in st: stage_sculpt(sp, G, V)
    for nm in ('hair', 'guitar'):
        if nm in st and (a.char, nm) in STAGES: STAGES[(a.char, nm)](sp, G, V, raw)
    if 'warm' in st and a.char == 'charlie':
        stage_warm(sp, G, V, CAST_SKIN, sp.get('warm_amt', 0.85))
    if 'sclera' in st: stage_sclera(sp, G, V, raw)
    d = dict(clean); d['occ'] = V['occ']; d['rgb'] = V['rgb']
    np.savez_compressed(a.out, **d)
    print('saved', a.out)


if __name__ == '__main__':
    main()
