#!/usr/bin/env python3
"""r9b: repaint the FACE of a raw Hunyuan voxel figure (colour only; geometry untouched).

  facepaint_r9b.py paint   <char> <in.npz> <out.npz> [--preview out.png]
  facepaint_r9b.py preview <npz> <out.png>          (head close-ups: front, 3/4, side)

Method: a 2D face canvas at the model's own voxel grid (front orthographic, +z), painted procedurally from per-character
landmarks (authored in the 390 model's voxel indices, carried to any density through world units):
  1. base skin: the old face (incl. the dark Hunyuan eye/brow/lip smudges) is replaced inside a feathered face mask by a
     smooth skin field (normalized blur of the clean skin columns), recoloured warm (OKLab target L / chroma / hue);
  2. soft cheek blush; 3. pixel-art eyes (white sclera, dark iris, 1-voxel catchlight, upper lash line, soft lower lid);
  4. soft-black brows; 5. small lip colour with lifted corners; 6. a tiny nose shadow.
The canvas is projected back along -z onto the surface voxels of each column: features only onto the front layer
(z >= front - 1), base skin a few voxels deep, only onto voxels that were skin-like (never hair / cap / ears' hair).
All other skin of the head + neck gets the same warm colour transform per voxel, so face, ears and neck stay one tone.
Frame (mesh2vox): +y up, +z facing, +x = character's LEFT (image-right in a front view).
"""
import argparse, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mesh2vox as M  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
R9 = ROOT / 'engine/out/review/chars3d_r7/r9'

# landmarks in the 390 model's voxel index coords (voxel i centre = i); eyes = (x, y) centres; ex = eye half-width
SPEC = {
    'jade': dict(ref=R9 / 'jade/work/vox_jp_mv4j_s7_canon.npz',
                 eyes=[(59, 348), (75, 348)], ew=3.5, eh=2.5, iris_w=1.5,
                 brows=[(59, 353.6, 0.0), (75, 353.8, 0.7)], brow_len=3.6, brow_th=1.25,
                 mouth=(67, 337), mouth_w=1.6, nose=(67, 340.6),
                 cheeks=[(57, 342.5), (77, 342.5)], blush=0.40,
                 face=(67, 345, 15.5, 16), y_skin=(326, 368), clear_L=0.42,
                 skin=(0.865, 0.052, 48.0), skin_keep=0.45,
                 iris=(58, 36, 30), iris_lo=(122, 82, 60), lash=(30, 22, 22), brow=(46, 36, 34),
                 lip=(198, 118, 116), lip_lo=(226, 156, 150), flick=True, lash_th=1.0),
    'max': dict(ref=R9 / 'max/vox/full_390_clean.npz',
                eyes=[(59, 356.5), (73, 356.5)], ew=3.0, eh=2.0, iris_w=1.5,
                brows=[(59, 361.8, 0.3), (73, 361.8, 0.3)], brow_len=3.8, brow_th=1.2,
                mouth=(66, 341.5), mouth_w=2.0, lip_lo_a=0.0, lip_a=0.6, corner_a=0.8, nose=(66, 346),
                cheeks=[(56.5, 350.5), (75.5, 350.5)], blush=0.15,
                face=(66.5, 353, 16, 19), y_skin=(318, 372), clear_L=0.36,
                skin=(0.815, 0.058, 56.0), skin_keep=0.45,
                iris=(34, 26, 24), iris_lo=(92, 66, 52), lash=(24, 20, 20), brow=(32, 28, 28),
                lip=(170, 112, 100), lip_lo=(206, 150, 134), flick=False, lash_th=1.0),
    'charlie': dict(ref=R9 / 'charlie/vox/front_390_clean.npz',
                    eyes=[(73, 356.5), (88, 356.5)], ew=3.0, eh=2.0, iris_w=1.5,
                    brows=[(73, 361.3, 0.4), (88, 361.3, 0.4)], brow_len=3.8, brow_th=1.2,
                    mouth=(80.5, 344.5), mouth_w=2.0, lip_lo_a=0.0, lip_a=0.6, corner_a=0.8, half_smile=1, nose=(80.5, 348.3),
                    cheeks=[(70.5, 350), (90.5, 350)], blush=0.17,
                    face=(80.5, 350, 15, 19), y_skin=(318, 364), clear_L=0.30,
                    skin=(0.765, 0.068, 58.0), skin_keep=0.45,
                    iris=(40, 28, 22), iris_lo=(104, 72, 48), lash=(30, 22, 18), brow=(44, 32, 26),
                    lip=(160, 100, 82), lip_lo=(200, 140, 118), flick=False, lash_th=1.0),
}
WHITE = np.array([251, 250, 246.])


def lab2srgb(lab):
    lab = np.asarray(lab, np.float64)
    M2i = np.linalg.inv(np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099],
                                  [0.0259040371, 0.7827717662, -0.8086757660]]))
    M1i = np.linalg.inv(np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566],
                                  [0.0883024619, 0.2817188376, 0.6299787005]]))
    l = (lab @ M2i.T) ** 3 @ M1i.T
    l = np.clip(l, 0, 1)
    c = np.where(l <= 0.0031308, 12.92 * l, 1.055 * l ** (1 / 2.4) - 0.055)
    return np.clip(c * 255, 0, 255)


def load(p):
    z = np.load(p)
    return {k: z[k] for k in z.files}


def is_skin(lab, Lmin):
    C = np.hypot(lab[..., 1], lab[..., 2]); h = np.degrees(np.arctan2(lab[..., 2], lab[..., 1]))
    return (lab[..., 0] > Lmin) & (C > 0.018) & (C < 0.14) & (h > 20) & (h < 95)


def warm(lab, sp, Lref):
    """skin colour transform: lightness pulled to the target (keeping a part of the shading), chroma/hue set warm."""
    Lt, Ct, ht = sp['skin']
    out = lab.copy()
    out[..., 0] = Lt + sp['skin_keep'] * (lab[..., 0] - Lref)
    C = np.hypot(lab[..., 1], lab[..., 2]); Cm = Ct * np.clip(0.75 + 0.25 * C / max(np.median(C), 1e-3), 0.8, 1.25)
    out[..., 1] = Cm * np.cos(np.radians(ht)); out[..., 2] = Cm * np.sin(np.radians(ht))
    return out


def paint(char, V):
    sp = SPEC[char]
    ref = load(sp['ref'])
    s0, o0 = float(ref['voxel_size']), np.asarray(ref['origin'], float)
    s, o = float(V['voxel_size']), np.asarray(V['origin'], float)
    k = s0 / s                                           # target voxels per 390 voxel

    def P(x, y):                                         # 390 index coords -> target index coords
        return ((x + 0.5) * s0 + o0[0] - o[0]) / s - 0.5, ((y + 0.5) * s0 + o0[1] - o[1]) / s - 0.5

    occ = V['occ']; rgb = V['rgb'].astype(np.float64)
    X, Y, Z = occ.shape
    any_ = occ.any(2); zf = np.where(any_, Z - 1 - np.argmax(occ[:, :, ::-1], 2), -1)
    front = rgb[np.arange(X)[:, None], np.arange(Y)[None], np.maximum(zf, 0)]
    flab = M.srgb2oklab(front.reshape(-1, 3)).reshape(X, Y, 3)
    xi, yi = np.meshgrid(np.arange(X), np.arange(Y), indexing='ij')

    # ---- face mask (2D): ellipse, feathered; only skin-like or old-feature (non-hair) columns
    fx, fy = P(sp['face'][0], sp['face'][1]); rx, ry = sp['face'][2] * k, sp['face'][3] * k
    er = np.hypot((xi - fx) / rx, (yi - fy) / ry)
    nonhair = any_ & (flab[..., 0] > sp['clear_L'])
    skin2 = any_ & is_skin(flab, 0.5)
    fmask = nonhair & (er < 1.0)
    # the face surface depth: hair strands in front of the face (fringe) are excluded by depth
    zs = np.where(skin2 & (er < 1.0), zf, np.nan)
    w = np.isfinite(zs).astype(float); zz = np.nan_to_num(zs)
    zsm = ndi.gaussian_filter(zz, 2.5 * k) / np.maximum(ndi.gaussian_filter(w, 2.5 * k), 1e-6)
    fmask &= zf <= zsm + 2.5 * k
    alpha_face = np.clip((1.0 - er) / 0.18, 0, 1) * fmask

    # ---- base skin field: normalized blur of clean skin columns (old dark features excluded)
    Lmed = np.median(flab[skin2 & (er < 0.8), 0])
    clean = skin2 & (flab[..., 0] > Lmed - 0.07) & (er < 1.15)
    wcl = clean.astype(float)
    base = np.stack([ndi.gaussian_filter(flab[..., c] * wcl, 2.2 * k) for c in range(3)], -1) / \
        np.maximum(ndi.gaussian_filter(wcl, 2.2 * k), 1e-6)[..., None]
    base_w = warm(base, sp, Lmed)
    canvas = lab2srgb(base_w)

    feat = np.zeros((X, Y, 3)); fa = np.zeros((X, Y))   # feature layer (front layer only)

    def put(mask, col, a=1.0):
        a = np.asarray(a, float) * mask
        feat[:] = feat * (1 - a[..., None]) + np.asarray(col, float) * a[..., None]
        fa[:] = np.maximum(fa, a)

    # blush (soft, onto the base canvas)
    for cx, cy in sp['cheeks']:
        bx, by = P(cx, cy)
        g = np.exp(-(((xi - bx) / (2.8 * k)) ** 2 + ((yi - by) / (1.7 * k)) ** 2))
        a = sp['blush'] * g * alpha_face
        canvas = canvas * (1 - a[..., None]) + np.array([236, 138, 138.]) * a[..., None]

    skin_dark = canvas * np.array([0.80, 0.72, 0.70])  # warm shadow tone of the local skin
    # nose: tiny soft shadow under the tip
    nx, ny = P(*sp['nose'])
    m = (np.abs(xi - nx) <= 0.75 * k) & (np.abs(yi - ny) <= 0.5 * max(k, 1.0))
    nose = m.astype(float) * 0.55
    canvas = canvas * (1 - nose[..., None]) + skin_dark * nose[..., None]

    # mouth: soft smile (centre line + lifted corners + a little lower lip colour)
    mx, my = P(*sp['mouth']); mw = sp['mouth_w'] * k
    u = xi - mx; v = (yi - my) / k
    put((np.abs(u) <= mw) & (np.abs(v) <= 0.5), sp['lip'], sp.get('lip_a', 0.85))
    put((np.abs(u) > mw) & (np.abs(u) <= mw + 1.0 * k) & (v > 0.5) & (v <= 1.5), sp['lip'], sp.get('corner_a', 0.6))
    hs = sp.get('half_smile', 0)                     # +1: the image-right corner lifts one more step (half-smile)
    if hs:
        put((u * hs > mw + 1.0 * k) & (u * hs <= mw + 2.0 * k) & (v > 1.5) & (v <= 2.5), sp['lip'], sp.get('corner_a', 0.6))
    put((np.abs(u) <= mw - 0.5 * k) & (v < -0.5) & (v >= -1.5), sp['lip_lo'], sp.get('lip_lo_a', 0.35))

    # eyes
    lx = []
    for i, (ex, ey) in enumerate(sp['eyes']):
        cx, cy = P(ex, ey); lx.append(cx)
        outward = -1 if i == 0 else 1                   # image-left eye: outer corner at -x
        u = (xi - cx) / k; v = (yi - cy) / k            # 390 units
        uo = u * outward                                # + towards the outer corner
        ew, eh = sp['ew'], sp['eh']
        opening = (np.abs(u) <= ew) & (v >= -eh) & (v <= eh) & ~((np.abs(u) > ew - 1.0) & (v < -eh + 1.0))
        put(opening, WHITE, 1.0)
        iris = opening & (np.abs(u - 0.0) <= sp['iris_w'] + 0.01) & (v <= eh)
        # iris: dark at the top (pupil), lighter warm at the bottom row
        put(iris, sp['iris'], 1.0)
        put(iris & (v < -eh + 1.5), sp['iris_lo'], 0.85)
        # catchlight: 1 voxel, upper image-left of the iris (key light from image-left)
        icols = np.arange(int(np.ceil(cx - sp['iris_w'] * k - 0.01)), int(np.floor(cx + sp['iris_w'] * k + 0.01)) + 1)
        hx = icols[0] + (1 if len(icols) >= 4 else 0); hy = np.round(cy + (eh - 1.0) * k)
        put((xi == hx) & (yi == hy), WHITE, 1.0)
        # upper lash line (+ outer flick for Jade)
        th = sp['lash_th']
        put((np.abs(u) <= ew + 0.3) & (v > eh) & (v <= eh + th), sp['lash'], 1.0)
        if sp['flick']:
            put((uo > ew - 0.5) & (uo <= ew + 1.0) & (v > eh - 0.5) & (v <= eh + 0.5 + th), sp['lash'], 1.0)
        # soft lower lid
        put((np.abs(u) <= ew - 1.0) & (v < -eh) & (v >= -eh - 1.0), skin_dark * 0.92, 0.55)

    # brows: soft black arcs, thicker at the inner end
    for i, (bx0, by0, arch) in enumerate(sp['brows']):
        cx, cy = P(bx0, by0)
        outward = -1 if i == 0 else 1
        u = (xi - cx) / k; v = (yi - cy) / k; uo = u * outward
        L = sp['brow_len']
        arc = arch * (1 - (u / L) ** 2) - 0.25 * np.clip(uo, 0, None) / L
        th = sp['brow_th'] * (1.0 + 0.35 * np.clip(-uo / L, 0, 1))
        put((np.abs(u) <= L) & (np.abs(v - arc) <= th / 2 + 0.01), sp['brow'], 0.92)

    # ---- project onto the voxels
    lab_all = np.zeros(occ.shape + (3,))
    surf = occ & ~ndi.binary_erosion(occ, iterations=1)
    si = np.argwhere(surf)
    sl = M.srgb2oklab(rgb[surf])
    y0, y1 = P(0, sp['y_skin'][0])[1], P(0, sp['y_skin'][1])[1]
    sk = is_skin(sl, 0.45) & (si[:, 1] >= y0) & (si[:, 1] <= y1)
    new = rgb[surf].copy()
    # (a) every skin voxel of head + neck: warm transform
    new[sk] = lab2srgb(warm(sl[sk], sp, Lmed))
    # (b) face columns: base canvas a few voxels deep, features on the front layer
    cx_, cy_ = si[:, 0], si[:, 1]
    depth = zf[cx_, cy_] - si[:, 2]
    af = alpha_face[cx_, cy_]
    okb = (af > 0) & (depth <= 3.0 * k) & (sk | (sl[:, 0] > sp['clear_L']))
    new[okb] = new[okb] * (1 - af[okb, None]) + canvas[cx_[okb], cy_[okb]] * af[okb, None]
    okf = (fa[cx_, cy_] > 0) & (depth <= 1.0 * k) & (alpha_face[cx_, cy_] > 0.5)
    a = fa[cx_[okf], cy_[okf]][:, None]
    new[okf] = new[okf] * (1 - a) + feat[cx_[okf], cy_[okf]] * a
    out = rgb.copy(); out[surf] = new
    V2 = dict(V); V2['rgb'] = np.clip(np.round(out), 0, 255).astype(np.uint8)
    return V2


def preview(V, out):
    """head close-ups (front / 3/4 / side) with the soft-edge voxel renderer, side by side."""
    from PIL import Image
    import rawvox_r9 as RV
    occ = V['occ']; s = float(V['voxel_size']); o = np.asarray(V['origin'], float)
    idx = np.argwhere(occ); C = (idx + 0.5) * s + o
    top = C[:, 1].max(); h = top - C[:, 1].min()
    hm = C[:, 1] > top - 0.17 * h
    ims = []
    for yaw in (0, 315, 270):
        x, y, d = M.cam(C[hm], yaw, 0)
        cx = 0.5 * (np.quantile(x, 0.05) + np.quantile(x, 0.95))
        hv = 0.21 * h; hw = hv * 0.75
        win = (cx - hw / 2, cx + hw / 2, top - hv, top + 0.01 * h)
        Vd = dict(occ=occ, rgb=V['rgb'], size=s, origin=o)
        im, hit = RV.render_vox_soft(Vd, win, 520 / hw, yaw, 0)
        a = np.asarray(im).copy(); a[~hit] = (206, 206, 202); ims.append(Image.fromarray(a))
    W = sum(i.width for i in ims); H = max(i.height for i in ims)
    c = Image.new('RGB', (W, H), (206, 206, 202)); x = 0
    for i in ims: c.paste(i, (x, 0)); x += i.width
    c.save(out); print('preview', out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['paint', 'preview'])
    ap.add_argument('args', nargs='+'); ap.add_argument('--preview')
    a = ap.parse_args()
    if a.cmd == 'paint':
        char, src, dst = a.args
        V = load(src)
        V2 = paint(char, V)
        np.savez_compressed(dst, **V2); print('wrote', dst)
        if a.preview: preview(V2, a.preview)
    else:
        preview(load(a.args[0]), a.args[1])


if __name__ == '__main__':
    main()
