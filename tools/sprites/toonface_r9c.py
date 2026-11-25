#!/usr/bin/env python3
"""r9c exp1: make the whole FACE read as a soft cartoon (geometry + paint in one style) on a raw Hunyuan voxel figure.

  toonface_r9c.py paint   <char> <in.npz> <out.npz> [--preview out.png] [--set key=val ...]
  toonface_r9c.py preview <npz> <out.png>

Jade's r9b verdict: big cartoon eyes painted onto realistic heads look uncanny. So the face GEOMETRY is stylised first,
then simple eyes are painted to match:
  GEOMETRY (voxel space, inside a feathered 3D face weight: face ellipse x front shell x away-from-hair; hair, ears, back of
  the head, neck and body untouched):
   - signed distance field of the head crop; optional lower-face lift (chin moves up = shorter lower face, larger
     cranium-to-face ratio, lower-set-looking features);
   - strong gaussian smoothing of the SDF (removes nose, lips, nasolabial folds, cheekbones, brow ridge, eye sockets;
     rounds jaw + chin);
   - small authored terms: tiny nose bump, soft cheek fullness, chin pull-back, optional eye-plane flattening;
   - re-threshold, blended with the original by the weight; new voxels take the nearest old colour.
  PAINT (front projection along +z, toon style, few colours):
   - all head+neck skin -> one warm skin tone with only a little of the old shading kept (no baked realistic shading);
   - soft blush; eyes = dark iris shape (darkest at the top, a warm lighter bottom row), 1 catchlight, thick upper lash
     line (+ outer flick for Jade), a 1-voxel white at each side only (no sclera rim), small simple brows, tiny mouth.
Landmarks are authored in the r9 390 grid (index coords) and carried to any density through world units (as r9b).
Frame (mesh2vox): +y up, +z facing, +x = character's LEFT (image-right in a front view).
"""
import argparse, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mesh2vox as M  # noqa: E402
import facepaint_r9b as FP  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
R9 = ROOT / 'engine/out/review/chars3d_r7/r9'

BASE = dict(
    r_open=3.0,           # morphological opening radius (390 vox): removes nose, lips, brow ridge (narrow bumps)
    r_close=2.5,          # closing radius: fills eye sockets, nasolabial folds (narrow dents)
    sigma=1.3,            # final SDF smoothing (390 voxels)
    push=0.0,             # whole face plane pushed forward (390 vox)
    shell=13.0,           # front shell depth affected (390 voxels behind the face front)
    hair_gap=1.5,         # keep this far (390 vox) from hair voxels untouched
    nose_a=1.1, nose_s=(1.3, 1.1),      # tiny nose bump: height (vox) and sigma x,y
    cheek_a=0.9, cheek_s=(3.5, 3.0),    # cheek fullness
    chin_a=0.0, chin_s=(4.0, 2.5),      # chin pull-back (positive = moves in)
    eyeflat_a=0.0,                      # >0 pushes the eye band out (fills sockets), <0 recesses
    lift=0.0,             # lower-face lift (390 vox the chin moves up)
    jaw_a=0.0, jaw_s=(2.5, 3.5),       # jaw-corner pull-in (narrower, rounder jaw)
    skin_keep=0.12,
    skin_dE=0.12,         # max OKLab distance (chroma weighted) from the face skin for the skin recolour       # share of the old shading kept in the skin colour
    blush=0.32,
    iris_w=2, iris_h=5, white=1, lash_ext=1, lash_th=1, flick=False,
    brow_len=4, brow_gap=3.5, brow_th=1,
    mouth_w=1, smile=1, half_smile=0,
)

SPEC = {
    # landmarks: r9 390-grid index coords (pre-lift; chin/jaws given after the lift)
    'jade': dict(BASE, ref=R9 / 'jade/work/vox_jp_mv4j_s7_canon.npz',
                 face=(67, 343, 15.0, 13.0, 15.0),           # cx, cy, rx, ry_up, ry_down (weight ellipse)
                 eyes=[(59, 347.5), (75, 347.5)], nose=(67, 340.6), mouth=(67, 336.6), chin=(67, 330.5),
                 cheeks=[(57.5, 341.5), (76.5, 341.5)], jaws=[(55.5, 336), (78.5, 336)],
                 y_skin=(318, 368), clear_L=0.42, skin=(0.865, 0.052, 48.0),
                 r_open=4.0, push=0.6, nose_a=1.4, lift=1.5, jaw_a=1.0,
                 flick=True, iris_w=2, iris_h=6, brow_len=3.5, brow_gap=3.0,
                 iris=(52, 32, 28), iris_lo=(128, 84, 58), lash=(34, 24, 24), brow=(52, 40, 36),
                 lip=(196, 110, 108)),
    'max': dict(BASE, ref=R9 / 'max/vox/full_390_clean.npz',
                face=(66.5, 351, 17.0, 13.0, 21.0),
                eyes=[(59, 355.5), (73, 355.5)], nose=(66, 347.5), mouth=(66, 343.5), chin=(66, 336),
                cheeks=[(57, 349.5), (76, 349.5)], jaws=[(54, 342), (79, 342)],
                y_skin=(318, 372), clear_L=0.36, skin=(0.815, 0.058, 56.0), blush=0.18,
                r_open=4.5, r_close=3.0, push=0.8, nose_a=1.4, lift=5.0, jaw_a=2.5, chin_a=1.0, cheek_a=0.4,
                iris_h=5, brow_len=5, brow_tip=0, brow_gap=3.5,
                iris=(34, 26, 24), iris_lo=(96, 68, 52), lash=(26, 22, 22), brow=(34, 30, 30),
                lip=(168, 104, 94)),
    'charlie': dict(BASE, ref=R9 / 'charlie/vox/front_390_clean.npz',
                    face=(80.5, 349, 16.0, 13.0, 20.0),
                    eyes=[(73, 355.5), (88, 355.5)], nose=(80.5, 349.5), mouth=(80.5, 345.5), chin=(80.5, 338.5),
                    cheeks=[(71, 350), (90, 350)], jaws=[(68, 345), (93, 345)],
                    y_skin=(318, 364), clear_L=0.30, skin=(0.765, 0.068, 58.0), blush=0.2, half_smile=1,
                    r_open=4.5, r_close=3.0, push=0.8, nose_a=1.4, lift=4.5, jaw_a=2.5, chin_a=1.0, cheek_a=0.5,
                    iris_h=5, brow_len=5, brow_tip=0, brow_gap=3.5,
                    iris=(40, 28, 22), iris_lo=(108, 74, 48), lash=(32, 24, 20), brow=(46, 34, 28),
                    lip=(156, 96, 80)),
}
WHITE = np.array([251, 250, 246.])


def load(p):
    z = np.load(p)
    return {k: z[k] for k in z.files}


def sdf(occ):
    return ndi.distance_transform_edt(~occ) - ndi.distance_transform_edt(occ) + 0.0


def stylise(sp, V):
    ref = load(sp['ref'])
    s0, o0 = float(ref['voxel_size']), np.asarray(ref['origin'], float)
    s, o = float(V['voxel_size']), np.asarray(V['origin'], float)
    k = s0 / s

    def P(x, y):
        return ((x + 0.5) * s0 + o0[0] - o[0]) / s - 0.5, ((y + 0.5) * s0 + o0[1] - o[1]) / s - 0.5

    occ = V['occ']; rgb = V['rgb']
    X, Y, Z = occ.shape
    cx, cy = P(sp['face'][0], sp['face'][1]); rx, ryu, ryd = [r * k for r in sp['face'][2:]]
    # crop
    m = int(8 * k)
    x0, x1 = int(max(0, cx - rx - m)), int(min(X, cx + rx + m))
    y0, y1 = int(max(0, cy - ryd - 2 * m)), int(min(Y, cy + ryu + m))
    sl = (slice(x0, x1), slice(y0, y1), slice(0, Z))
    o_c = occ[sl]; r_c = rgb[sl]
    xi, yi, zi = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1), np.arange(Z), indexing='ij')
    lab = M.srgb2oklab(r_c.reshape(-1, 3).astype(np.float64)).reshape(r_c.shape)
    hair = o_c & (lab[..., 0] <= sp['clear_L'])
    # face front depth (skin columns in the ellipse)
    ry = np.where(yi[..., 0] >= cy, ryu, ryd)
    er = np.hypot((xi[..., 0] - cx) / rx, (yi[..., 0] - cy) / ry)
    any_ = o_c.any(2); zf = np.where(any_, Z - 1 - np.argmax(o_c[:, :, ::-1], 2), -1)
    skin2 = FP.is_skin(lab[np.arange(o_c.shape[0])[:, None], np.arange(o_c.shape[1])[None], np.maximum(zf, 0)], 0.5) & any_
    zface = np.median(zf[skin2 & (er < 0.7)])
    # 3D weight
    we = np.clip((1.0 - er) / 0.30, 0, 1)
    we = we * we * (3 - 2 * we)
    wz = np.clip((zi - (zface - sp['shell'] * k)) / (4.0 * k), 0, 1)
    dh = ndi.distance_transform_edt(~hair)
    wh = np.clip((dh - sp['hair_gap'] * k) / (2.5 * k), 0, 1)
    w = we[..., None] * wz * wh
    # SDF + lower-face lift (content below the eyes moves up)
    d = sdf(o_c)
    if sp['lift'] > 0:
        ey = P(0, sp['eyes'][0][1])[1]; chy = P(0, sp['chin'][1])[1]
        t = np.clip((ey - yi) / max(ey - chy, 1), 0, None)          # 0 at the eyes, 1 at the chin
        u = sp['lift'] * k * np.where(t <= 1, t, np.clip(1 - (t - 1) * (ey - chy) / (10 * k), 0, 1))
        u = u * (we[..., None] > 0) * wz
        u = ndi.gaussian_filter(u, 1.5 * k)
        d = ndi.map_coordinates(d, [xi - x0, yi - y0 - u, zi], order=1, mode='nearest')
    # morphological opening then closing on the (lifted) shape: volume-preserving for broad forms, kills narrow detail
    sh = d < 0
    if sp['r_open'] > 0:
        sh = ndi.distance_transform_edt(~(ndi.distance_transform_edt(sh) > sp['r_open'] * k)) <= sp['r_open'] * k
    if sp['r_close'] > 0:
        dil = ndi.distance_transform_edt(~sh) <= sp['r_close'] * k
        sh = ndi.distance_transform_edt(dil) > sp['r_close'] * k
    ds = ndi.gaussian_filter(sdf(sh), sp['sigma'] * k) - sp['push'] * k
    X2, Y2 = xi[..., 0], yi[..., 0]

    def g2(c, sg):
        px, py = P(*c)
        return np.exp(-0.5 * (((X2 - px) / (sg[0] * k)) ** 2 + ((Y2 - py) / (sg[1] * k)) ** 2))
    ey0, chy0 = sp['eyes'][0][1], sp['chin'][1]
    t_n = np.clip((ey0 - sp['nose'][1]) / (ey0 - chy0), 0, 1)
    bump = sp['nose_a'] * k * g2((sp['nose'][0], sp['nose'][1] + sp['lift'] * t_n), sp['nose_s'])
    for c in sp['cheeks']:
        bump += sp['cheek_a'] * k * g2(c, sp['cheek_s'])
    bump -= sp['chin_a'] * k * g2((sp['chin'][0], sp['chin'][1] + sp['lift']), sp['chin_s'])   # landmarks after the lift
    for c in sp.get('jaws', []):
        bump -= sp['jaw_a'] * k * g2(c, sp['jaw_s'])
    if sp['eyeflat_a']:
        for c in sp['eyes']:
            bump += sp['eyeflat_a'] * k * g2(c, (3.0, 2.0))
    ds = ds - bump[..., None] * wz
    dn = w * ds + (1 - w) * d
    occ_n = np.where(w > 0.02, dn < 0, o_c)
    occ_n = ndi.binary_fill_holes(occ_n)
    # drop small islands the reshaping cut loose (old lip / nose tips)
    lbl, n = ndi.label(occ_n)
    if n > 1:
        sz = ndi.sum(occ_n, lbl, range(1, n + 1)); big = np.argmax(sz) + 1
        changed = ndi.maximum(w > 0.02, lbl, range(1, n + 1))
        for j in range(1, n + 1):
            if j != big and sz[j - 1] < 60 * k ** 3 and changed[j - 1]:
                occ_n[lbl == j] = False
    # colours for added voxels: nearest old voxel
    # (skin-like source voxels only, so hair colour never spreads onto the face)
    src = o_c & FP.is_skin(lab, 0.45)
    ind = ndi.distance_transform_edt(~src, return_distances=False, return_indices=True)
    r_n = r_c.copy()
    add = occ_n & ~o_c
    r_n[add] = r_c[ind[0][add], ind[1][add], ind[2][add]]
    r_n[~occ_n] = 0
    occ2 = occ.copy(); rgb2 = rgb.copy()
    occ2[sl] = occ_n; rgb2[sl] = r_n
    print('stylise: added', int((occ_n & ~o_c).sum()), 'removed', int((o_c & ~occ_n).sum()), 'zface', zface)
    V2 = dict(V); V2['occ'] = occ2; V2['rgb'] = rgb2
    return V2


def paint(sp, V):
    ref = load(sp['ref'])
    s0, o0 = float(ref['voxel_size']), np.asarray(ref['origin'], float)
    s, o = float(V['voxel_size']), np.asarray(V['origin'], float)
    k = s0 / s

    def P(x, y):
        return ((x + 0.5) * s0 + o0[0] - o[0]) / s - 0.5, ((y + 0.5) * s0 + o0[1] - o[1]) / s - 0.5

    occ = V['occ']; rgb = V['rgb'].astype(np.float64)
    X, Y, Z = occ.shape
    any_ = occ.any(2); zf = np.where(any_, Z - 1 - np.argmax(occ[:, :, ::-1], 2), -1)
    front = rgb[np.arange(X)[:, None], np.arange(Y)[None], np.maximum(zf, 0)]
    flab = M.srgb2oklab(front.reshape(-1, 3)).reshape(X, Y, 3)
    xi, yi = np.meshgrid(np.arange(X), np.arange(Y), indexing='ij')
    cx, cy = P(sp['face'][0], sp['face'][1]); rx, ryu, ryd = [r * k for r in sp['face'][2:]]
    ry = np.where(yi >= cy, ryu, ryd)
    er = np.hypot((xi - cx) / rx, (yi - cy) / ry)
    skin2 = any_ & FP.is_skin(flab, 0.5)
    nonhair = any_ & (flab[..., 0] > sp['clear_L'])
    zs = np.where(skin2 & (er < 1.0), zf, np.nan)
    wv = np.isfinite(zs).astype(float); zz = np.nan_to_num(zs)
    zsm = ndi.gaussian_filter(zz, 2.5 * k) / np.maximum(ndi.gaussian_filter(wv, 2.5 * k), 1e-6)
    fmask = nonhair & (er < 1.08) & (zf <= zsm + 2.5 * k)
    alpha_face = np.clip((1.08 - er) / 0.15, 0, 1) * fmask
    Lmed = np.median(flab[skin2 & (er < 0.8), 0])
    spw = dict(skin=sp['skin'], skin_keep=sp['skin_keep'])
    Lt, Ct, ht = sp['skin']
    skin_col = FP.lab2srgb(np.array([Lt, Ct * np.cos(np.radians(ht)), Ct * np.sin(np.radians(ht))]))
    canvas = np.broadcast_to(skin_col, (X, Y, 3)).copy()
    feat = np.zeros((X, Y, 3)); fa = np.zeros((X, Y))

    def put(mask, col, a=1.0):
        a = np.asarray(a, float) * mask
        feat[:] = feat * (1 - a[..., None]) + np.asarray(col, float) * a[..., None]
        fa[:] = np.maximum(fa, a)

    for bx0, by0 in sp['cheeks']:
        bx, by = P(bx0, by0 - 0.5)
        g = np.exp(-(((xi - bx) / (2.6 * k)) ** 2 + ((yi - by) / (1.6 * k)) ** 2))
        a = sp['blush'] * g
        canvas = canvas * (1 - a[..., None]) + np.array([240, 140, 140.]) * a[..., None]

    def R(v):          # 390 units -> integer voxel counts at this density
        return max(1, int(round(v * k)))
    # eyes: pixel-art shapes on the target grid, built around integer centres
    for i, (ex, ey) in enumerate(sp['eyes']):
        ecx, ecy = P(ex, ey)
        out_dir = -1 if i == 0 else 1
        iw = R(sp['iris_w'] * 2) ; ih = R(sp['iris_h']); wt = R(sp['white']) if sp['white'] else 0
        xl = int(round(ecx - iw / 2)); xr = xl + iw - 1                  # iris columns
        yb = int(round(ecy - ih / 2)); yt = yb + ih - 1                  # iris rows
        iris = (xi >= xl) & (xi <= xr) & (yi >= yb) & (yi <= yt)
        # rounded bottom corners
        corner = ((xi == xl) | (xi == xr)) & (yi == yb)
        put(iris & ~corner, sp['iris'])
        lo = iris & ~corner & (yi < yb + R(1.6)) & (np.abs(xi - (xl + xr) / 2) < iw / 2 - 0.6)
        put(lo, sp['iris_lo'], 0.9)
        # whites: one column each side, below the lash line
        if wt:
            wm = (((xi >= xl - wt) & (xi < xl)) | ((xi > xr) & (xi <= xr + wt))) & (yi >= yb + R(1)) & (yi <= yt - R(0.5))
            put(wm, WHITE)
        # catchlight: upper, towards image-left (key light)
        cs = R(1.0) if k < 1.2 else 2
        hx = xl + (1 if iw >= 4 else 0); hy = yt - R(1)
        put((xi >= hx) & (xi < hx + cs) & (yi <= hy) & (yi > hy - cs), WHITE)
        # upper lash line across, extending past the whites, outer end dips one step (+ flick)
        le = wt + R(sp['lash_ext'])
        lt = R(sp['lash_th'])
        lash = (xi >= xl - le) & (xi <= xr + le) & (yi > yt) & (yi <= yt + lt)
        put(lash, sp['lash'])
        oc = xr + le if out_dir > 0 else xl - le
        put((xi == oc) & (yi == yt), sp['lash'])
        if sp['flick']:
            put((xi == oc + out_dir) & (yi > yt) & (yi <= yt + lt + R(1)), sp['lash'])
    # brows: short soft lines above each eye, inner end 1 step lower than the outer middle
    for i, (ex, ey) in enumerate(sp['eyes']):
        ecx, ecy = P(ex, ey + sp['iris_h'] / 2 + sp['brow_gap'])
        out_dir = -1 if i == 0 else 1
        L = R(sp['brow_len']); th = R(sp['brow_th'])
        xs = np.arange(L) - L // 2
        for j, dx in enumerate(xs):
            xx = int(round(ecx)) + dx * out_dir
            yy = int(round(ecy)) - (R(sp.get('brow_tip', 1)) if dx == xs[-1] else 0)
            put((xi == xx) & (yi > yy - th) & (yi <= yy), sp['brow'], 0.9)
    # mouth: tiny; centre line + lifted corners
    ey0, chy0 = sp['eyes'][0][1], sp['chin'][1]
    t_m = np.clip((ey0 - sp['mouth'][1]) / (ey0 - chy0), 0, 1)
    mx, my = P(sp['mouth'][0], sp['mouth'][1] + sp['lift'] * t_m); mxi, myi = int(round(mx)), int(round(my))
    mw = R(sp['mouth_w'])
    put((np.abs(xi - mxi) <= mw) & (yi == myi), sp['lip'], 0.95)
    if sp['smile']:
        for sgn in (-1, 1):
            ext = 1 + (1 if sp['half_smile'] and sgn == sp['half_smile'] else 0)
            for e in range(1, ext + 1):
                put((xi == mxi + sgn * (mw + e)) & (yi == myi + e), sp['lip'], 0.8)
    # ---- project
    surf = occ & ~ndi.binary_erosion(occ, iterations=1)
    si = np.argwhere(surf)
    sl = M.srgb2oklab(rgb[surf])
    y0, y1 = P(0, sp['y_skin'][0])[1], P(0, sp['y_skin'][1])[1]
    sk = FP.is_skin(sl, 0.45) & (si[:, 1] >= y0) & (si[:, 1] <= y1)
    # only voxels close to the face's own skin colour (headphone rims / warm jacket tints are skin-hued too)
    ref_lab = np.median(flab[skin2 & (er < 0.8)], 0)
    dE = np.sqrt(((sl[:, 1:] - ref_lab[1:]) ** 2).sum(1) * 4 + (sl[:, 0] - ref_lab[0]) ** 2 * 0.5)
    sk &= dE < sp['skin_dE']
    new = rgb[surf].copy()
    new[sk] = FP.lab2srgb(FP.warm(sl[sk], spw, Lmed))
    cx_, cy_ = si[:, 0], si[:, 1]
    depth = zf[cx_, cy_] - si[:, 2]
    af = alpha_face[cx_, cy_]
    okb = (af > 0) & (depth <= 3.0 * k) & (sk | (sl[:, 0] > sp['clear_L']))
    new[okb] = new[okb] * (1 - af[okb, None]) + canvas[cx_[okb], cy_[okb]] * af[okb, None]
    okf = (fa[cx_, cy_] > 0) & (depth <= 1.0 * k) & (alpha_face[cx_, cy_] > 0.5)
    a = fa[cx_[okf], cy_[okf]][:, None]
    new[okf] = new[okf] * (1 - a) + feat[cx_[okf], cy_[okf]] * a
    out = rgb.copy(); out[surf] = new
    # interior voxels of the face shell: skin (in case the soft-edge renderer peeks)
    V2 = dict(V); V2['rgb'] = np.clip(np.round(out), 0, 255).astype(np.uint8)
    return V2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['paint', 'preview', 'geo'])
    ap.add_argument('args', nargs='+'); ap.add_argument('--preview'); ap.add_argument('--set', nargs='*', default=[])
    a = ap.parse_args()
    if a.cmd in ('paint', 'geo'):
        char, src, dst = a.args
        sp = dict(SPEC[char])
        for kv in a.set:
            kk, vv = kv.split('='); sp[kk] = type(BASE.get(kk, 0.0))(eval(vv)) if kk in BASE else eval(vv)
        V = load(src)
        V2 = stylise(sp, V)
        if a.cmd == 'paint':
            V2 = paint(sp, V2)
        np.savez_compressed(dst, **V2); print('wrote', dst)
        if a.preview: FP.preview(V2, a.preview)
    else:
        FP.preview(load(a.args[0]), a.args[1])


if __name__ == '__main__':
    main()
