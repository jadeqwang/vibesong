#!/usr/bin/env python3
"""r9d: Jade voxel post passes (P1 mesh frame; landmarks in r9 390-grid units via jadefix_r9b.W, so 390 + 520 both work).

  jadepost_r9d.py face  <base.npz> <face_src.npz> <out.npz> [--ell cx,cy,rx,ry] [--feather 2.5]
      paste the face (front half of the head, feathered ellipse in 390 units) from another retexture of the SAME mesh
      (identical occupancy), tone-matched on the skin in the feather ring.
  jadepost_r9d.py post  <in.npz> <out.npz> [--skin r,g,b] [--deterrace 0.75] [--strand 1] [--debug dir]
      1. skin warmth: all skin-like voxels (head, neck, midriff, hands) moved toward a target OKLab (keeps shading offsets)
      2. stray hair strand: thin dark hair voxels lying on the face skin around the image-left eye (her right, -x) -> skin
      3. skin bleed: skin-coloured voxels on the jacket (shoulders / collar / back) -> local jacket colour
      4. back dot: one flat colour; back panel + face: terrace AO compensation (see deterrace())
Frame: +y up, +z facing, +x = her LEFT.
"""
import argparse, json, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, str(Path(__file__).resolve().parent))
import jadefix_r9b as J  # noqa: E402

# r9 390-grid landmarks (P1): eyes y~349-352, x 56-63 (image-left, her right) / 72-79; mouth y~337; face centre x ~67.5
FACE_ELL = (67.5, 344.0, 17.0, 19.0)
HEAD_ZC = 48.0     # 390-z of the head centre at eye height (head z 28..73 at y 345; front half = z above this)


def srgb2lab(c):
    c = np.asarray(c, np.float64) / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    l = 0.4122214708 * c[..., 0] + 0.5363325363 * c[..., 1] + 0.0514459929 * c[..., 2]
    m = 0.2119034982 * c[..., 0] + 0.6806995451 * c[..., 1] + 0.1073969566 * c[..., 2]
    s = 0.0883024619 * c[..., 0] + 0.2817188376 * c[..., 1] + 0.6299787005 * c[..., 2]
    l, m, s = np.cbrt(l), np.cbrt(m), np.cbrt(s)
    return np.stack([0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
                     1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
                     0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s], -1)


def lab2srgb(L):
    L = np.asarray(L, np.float64)
    l = (L[..., 0] + 0.3963377774 * L[..., 1] + 0.2158037573 * L[..., 2]) ** 3
    m = (L[..., 0] - 0.1055613458 * L[..., 1] - 0.0638541728 * L[..., 2]) ** 3
    s = (L[..., 0] - 0.0894841775 * L[..., 1] - 1.2914855480 * L[..., 2]) ** 3
    c = np.stack([4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
                  -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
                  -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s], -1)
    c = np.clip(c, 0, 1)
    c = np.where(c <= 0.0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - 0.055)
    return np.clip(np.round(c * 255), 0, 255).astype(np.uint8)


def skin_mask(rgb):
    c = rgb.astype(np.int32); r, g, b = c[..., 0], c[..., 1], c[..., 2]
    lab = srgb2lab(rgb)
    C = np.hypot(lab[..., 1], lab[..., 2]); h = np.degrees(np.arctan2(lab[..., 2], lab[..., 1]))
    return (r > g) & (g >= b) & (r - b > 20) & (lab[..., 0] > 0.62) & (C > 0.028) & (C < 0.14) & (h > 25) & (h < 74)


def front_visible(occ):
    """the front-most (max z) occupied voxel of every (x, y) column, i.e. what the front camera sees"""
    Z = occ.shape[2]
    zf = Z - 1 - np.argmax(occ[:, :, ::-1], 2)
    out = np.zeros(occ.shape, bool)
    xs, ys = np.nonzero(occ.any(2))
    out[xs, ys, zf[xs, ys]] = True
    return out


def grid_xyz(G):
    i = np.arange(G.shape[0]); j = np.arange(G.shape[1]); k = np.arange(G.shape[2])
    return [(a + 0.5) * G.vs + G.org[n] for n, a in enumerate((i, j, k))]


def ell_weight(G, ell, feather):
    """feathered face ellipse weight (front half of the head) as a full grid array."""
    cx, cy, rx, ry = ell
    X, Y, Z = grid_xyz(G)
    c = J.W([cx, cy, HEAD_ZC])
    dx = (X - c[0]) / (rx * J.U); dy = (Y - c[1]) / (ry * J.U)
    d = np.sqrt(dx[:, None] ** 2 + dy[None, :] ** 2)                      # (x, y)
    f = feather / max(rx, ry)
    w2 = np.clip((1 + f - d) / (2 * f), 0, 1)
    front = (Z > c[2]).astype(np.float32)
    return w2[:, :, None] * front[None, None, :]


def cmd_face(a):
    B, F = J.Grid(a.base), J.Grid(a.src)
    assert (B.occ == F.occ).all(), 'face source must share the occupancy'
    ell = tuple(map(float, a.ell.split(','))) if a.ell else FACE_ELL
    w = ell_weight(B, ell, a.feather) * B.occ
    ring = (w > 0.02) & (w < 0.98)
    # tone match in OKLab (additive), on skin-like voxels only (eyes / brows / lips keep their own values)
    LB, LF = srgb2lab(B.rgb), srgb2lab(F.rgb)
    core = np.zeros(B.occ.shape, bool)
    lo, hi = B.iidx(J.W([58, 330, HEAD_ZC])), B.iidx(J.W([77, 342, 95]))
    core[lo[0]:hi[0], lo[1]:hi[1], lo[2]:hi[2]] = True
    bs = B.occ & ~ndi.binary_erosion(B.occ)                     # surface only (interior colours are EDT fill)
    core &= front_visible(B.occ); ring &= bs
    rb, rf = np.median(LB[core], 0), np.median(LF[core], 0)
    dB = np.sqrt((0.6 * (LB[..., 0] - rb[0])) ** 2 + ((LB[..., 1:] - rb[1:]) ** 2).sum(-1))
    dF = np.sqrt((0.6 * (LF[..., 0] - rf[0])) ** 2 + ((LF[..., 1:] - rf[1:]) ** 2).sum(-1))
    sk = ring & (dB < 0.08) & (dF < 0.08)
    shift = (np.median(LB[sk], 0) - np.median(LF[sk], 0)) if sk.sum() > 30 else rb - rf
    gain = shift
    src = F.rgb.copy()
    m = B.occ & (w > 0) & (dF < 0.12)
    src[m] = lab2srgb(LF[m] + shift)
    src = src.astype(float)
    out = B.rgb.astype(float) * (1 - w[..., None]) + src * w[..., None]
    B.rgb = np.clip(np.round(out), 0, 255).astype(np.uint8)
    np.savez_compressed(a.out, occ=B.occ, rgb=B.rgb, **B.extra)
    print('face patch', int((w > 0.5).sum()), 'voxels; tone gain', np.round(gain, 3).tolist(), 'ring skin', int(sk.sum()))


def deterrace(G, region, nvec, strength, yaw, sigma=4.0, headroom=False):
    """Terrace rings = the renderer's shading, not paint: mesh2vox.render_vox shades each exposed face with
    shade(0.35 * face normal + 0.65 * smooth normal of the gaussian(1.6)-blurred occupancy) * ao(5x5 occlusion in front).
    On a gently curved voxel surface both terms oscillate with the 1-voxel steps (contour rings). Recompute that shading
    for the faces along nvec as seen from `yaw`, and multiply the colour by (smoothed shading / shading) ** strength, so the
    view the region is mostly seen from shows the smooth surface. Other views get a mild, partial version of the same."""
    import mesh2vox as M
    occ = G.occ
    nvec = np.array(nvec)
    pad = np.pad(occ, 1)
    front = np.roll(pad, tuple(-nvec), (0, 1, 2))
    exp = (pad & ~front)[1:-1, 1:-1, 1:-1]
    size = [1 if nvec[i] else 5 for i in range(3)]
    occl = ndi.uniform_filter(front.astype(np.float32), size=size, mode='constant')[1:-1, 1:-1, 1:-1]
    m = exp & region
    ii = np.argwhere(m)
    ao = 1.0 - 0.38 * occl[m]
    f = ndi.gaussian_filter(occ.astype(np.float32), 1.6)
    g = np.stack([np.gradient(f, axis=i)[m] for i in range(3)], -1)
    g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-6
    nmix = 0.35 * nvec[None] + 0.65 * (-g)
    nmix /= np.linalg.norm(nmix, axis=1, keepdims=True) + 1e-6
    shf = M.shade(M.ncam(nmix.astype(np.float64), yaw, 0.0), 0.78, 0.30)
    tot = np.zeros(occ.shape, np.float32); tot[m] = shf * ao
    num = ndi.gaussian_filter(tot, sigma); den = ndi.gaussian_filter(m.astype(np.float32), sigma)
    ref = num[m] / np.maximum(den[m], 1e-4)
    fac = (ref / tot[m]) ** strength
    # headroom: near-white cream cannot be brightened (clips at 255), so scale where the brightest needed factor fits
    hi = G.rgb[m].max(-1).astype(np.float32)
    need = np.quantile(fac * hi, 0.97) / 254.0
    if headroom and need > 1: fac = fac / need
    fac = np.minimum(fac, 254.0 / np.maximum(hi, 1))              # never clip a channel (clipping turned skin steps yellow-green)
    col = G.rgb[m].astype(np.float32) * fac[:, None]
    G.rgb[m] = np.clip(np.round(col), 0, 255).astype(np.uint8)
    return int(m.sum()), round(float(np.abs(fac - 1).mean()), 4)


def cmd_post(a):
    G = J.Grid(a.inp)
    dbg = {}
    X, Y, Z = grid_xyz(G)
    occ = G.occ
    k = G.k
    yi = lambda v: int(G.iidx(J.W([0, v, 0]))[1])  # noqa: E731
    zi = lambda v: int(G.iidx(J.W([0, 0, v]))[2])  # noqa: E731
    xi = lambda v: int(G.iidx(J.W([v, 0, 0]))[0])  # noqa: E731
    surf = occ & ~ndi.binary_erosion(occ)
    c = J.cls(G.rgb)
    # skin reference = median of a cheek/nose/mouth core box (390 units) on the front of the face
    core = np.zeros(occ.shape, bool)
    lo, hi = G.iidx(J.W([58, 330, HEAD_ZC])), G.iidx(J.W([77, 342, 95]))
    core[lo[0]:hi[0], lo[1]:hi[1], lo[2]:hi[2]] = True
    LAB = srgb2lab(G.rgb)
    ref = np.median(LAB[core & front_visible(occ)], 0)         # front-visible, same measure as r9d/jade/work/skinstat.py
    dist = np.sqrt((0.6 * (LAB[..., 0] - ref[0])) ** 2 + ((LAB[..., 1:] - ref[1:]) ** 2).sum(-1))
    skinlike = occ & (dist < 0.06)
    # where skin belongs: head (y >= 333), the neck cylinder (318..333, r 11 around x 67.5 / z 49), hands (y < 212, at the sides)
    U = (np.stack(np.meshgrid(*grid_xyz(G), indexing='ij'), -1) - J.REF_ORG) / J.U - 0.5      # 390-unit coords per voxel
    region = (U[..., 1] >= 333) | ((U[..., 1] >= 318) & (np.hypot(U[..., 0] - 67.5, U[..., 2] - 49) < 11)) | \
             ((U[..., 1] >= 320) & (U[..., 2] > 50) & (np.abs(U[..., 0] - 67.5) < 17)) | \
             ((U[..., 1] < 212) & (U[..., 1] > 150) & (np.abs(U[..., 0] - 67.5) > 22)) | \
             ((U[..., 1] > 234) & (U[..., 1] < 262) & (U[..., 2] > 46) & (np.abs(U[..., 0] - 67.5) < 28))   # bare midriff
    del U
    dbg['skin_ref'] = lab2srgb(ref).tolist()
    # ---- 2. stray strand over the image-left eye (her right eye, -x): thin hair voxels inside the eye/cheek box on the face
    if a.strand:
        bx = (slice(xi(52), xi(66) + 1), slice(yi(343), yi(362) + 1), slice(zi(HEAD_ZC), G.shape[2]))
        sub_rgb = G.rgb[bx]; sub_occ = occ[bx]
        hair = J.cls(sub_rgb)['hair'] & sub_occ
        skin = skinlike[bx] & sub_occ
        # front-most voxel per (x, y) column
        zz = np.where(sub_occ.any(2), sub_occ.shape[2] - 1 - np.argmax(sub_occ[:, :, ::-1], 2), -1)
        fx, fy = np.nonzero(zz >= 0)
        fh = np.zeros(zz.shape, bool); fs = np.zeros(zz.shape, bool)
        fh[fx, fy] = hair[fx, fy, zz[fx, fy]]; fs[fx, fy] = skin[fx, fy, zz[fx, fy]]
        # a strand = hair-front columns that have skin front columns on both sides within 3 voxels (x) -> thin
        r = max(2, int(round(2.5 * k)))
        left = ndi.maximum_filter1d(fs.astype(np.uint8), r + 1, axis=0, origin=-(r // 2)) > 0
        right = ndi.maximum_filter1d(fs.astype(np.uint8), r + 1, axis=0, origin=r // 2) > 0
        thin = fh & left & right
        # only keep thin runs that are connected to the eye band (avoid the face-frame locks at the very edge)
        n = 0
        skin_med = lab2srgb(ref)
        for x, y in zip(*np.nonzero(thin)):
            z = zz[x, y]
            # local skin colour from the 5x5 front neighbours
            xs = slice(max(0, x - 3), x + 4); ys = slice(max(0, y - 3), y + 4)
            nb = [sub_rgb[i, j, zz[i, j]] for i in range(xs.start, min(xs.stop, zz.shape[0])) for j in range(ys.start, min(ys.stop, zz.shape[1]))
                  if zz[i, j] >= 0 and fs[i, j]]
            col = np.median(nb, 0) if nb else skin_med
            gx, gy, gz = bx[0].start + x, bx[1].start + y, bx[2].start + z
            G.rgb[gx, gy, gz - max(1, int(round(k))) + 1:gz + 1] = col
            n += 1
        dbg['strand_voxels'] = n
    # ---- 3. skin bleed (Meshy tinted the jacket back / shoulders / shoe soles skin-pink): skin-like voxels OUTSIDE the skin
    # region -> keep lightness, take the chroma of the local cream (median a/b of the cream voxels)
    bleed = skinlike & ~region
    cream = occ & c['cream'] & ~skinlike & ~region
    ab = np.median(LAB[cream][:, 1:], 0)
    lab = LAB[bleed].copy(); lab[:, 1:] = ab
    G.rgb[bleed] = lab2srgb(lab)
    dbg['bleed'] = dict(n=int(bleed.sum()), cream_ab=np.round(ab, 4).tolist())
    # ---- 1. skin warmth: skin region voxels near the skin reference (wider tolerance: shading, lips, blush)
    # weight fades from 1 (dist < 0.11) to 0 (dist 0.17) so lighter/greyer step voxels and blush move with their neighbours
    wsk = np.clip((0.17 - dist) / 0.06, 0, 1) * (region & occ & (LAB[..., 0] > 0.55))
    skin = wsk > 0.5
    if a.skin:
        tgt = srgb2lab(np.array(list(map(float, a.skin.split(',')))))
        d = (tgt - ref) * a.skin_amt
        m = wsk > 0
        lab = srgb2lab(G.rgb[m]); wm = wsk[m][:, None]
        lab[:, :1] += d[:1] * wm                                   # lightness: shift (keeps shading)
        lab[:, 1:] += ((tgt[1:] - lab[:, 1:]) * a.chroma_pull + d[1:] * (1 - a.chroma_pull)) * wm   # hue/chroma: pull grey/green step voxels to the target
        G.rgb[m] = lab2srgb(lab)
        dbg['skin'] = dict(target=lab2srgb(tgt).tolist(), n=int(m.sum()), dlab=np.round(d, 4).tolist())
    # ---- 4. back dot flat + deterrace (back panel, face)
    c = J.cls(G.rgb)
    backp = np.zeros(occ.shape, bool); backp[xi(38):xi(100), yi(240):yi(330), :zi(42)] = True
    # grey band left where canon_paint removed Meshy's back orange stripe (it sampled shaded jacket) -> local cream
    band = np.zeros(occ.shape, bool); band[xi(40):xi(98), yi(258):yi(305), :zi(42)] = True
    Lb = srgb2lab(G.rgb)
    cr = band & occ & c['cream'] & ~c['paleblue']
    medL = np.median(Lb[cr][:, 0]) if cr.any() else 0.9
    grey = band & occ & ~c['paleblue'] & (G.rgb.max(-1) > 70) & ~c['orange'] & (Lb[..., 0] < medL - 0.05)
    good = band & occ & c['cream'] & ~grey & ~c['paleblue']
    if grey.any():
        idx = np.argwhere(grey); lo = np.maximum(idx.min(0) - 8, 0); hi = idx.max(0) + 9
        sl = tuple(slice(l, h) for l, h in zip(lo, hi))
        J.nconv_fill(G, sl, good[sl], grey[sl], 3.0 * k)
    dbg['back_grey_band'] = int(grey.sum())
    c = J.cls(G.rgb)
    pale = c['paleblue'] & backp & occ
    if pale.any():
        G.rgb[pale] = np.median(G.rgb[pale], 0).astype(np.uint8)
        dbg['dot_flat'] = dict(n=int(pale.sum()), col=G.rgb[pale][0].tolist())
    if a.deterrace > 0:
        fw = ell_weight(G, FACE_ELL, 0.5) > 0.5
        reg_face = fw & region & occ & (dist < 0.17) & (LAB[..., 0] > 0.55)
        dbg['deterrace_face'] = deterrace(G, reg_face, (0, 0, 1), a.deterrace, 0)
        # whole jacket back (torso + sleeves, behind the body centre), so the shading change has no box edge
        cj = J.cls(G.rgb)
        jb = np.zeros(occ.shape, bool); jb[:, yi(236):yi(334), :zi(50)] = True
        reg_back = jb & occ & (cj['jacket'] | cj['paleblue'] | cj['orange']) & (G.rgb.max(-1) > 90)
        dbg['deterrace_back'] = deterrace(G, reg_back, (0, 0, -1), a.deterrace, 180, headroom=True)
    np.savez_compressed(a.out, occ=G.occ, rgb=G.rgb, **G.extra)
    if a.debug:
        Path(a.debug).mkdir(parents=True, exist_ok=True)
        (Path(a.debug) / (Path(a.out).stem + '_post.json')).write_text(json.dumps(dbg, indent=1, default=float))
    print(json.dumps(dbg, default=float))


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    f = sp.add_parser('face'); f.add_argument('base'); f.add_argument('src'); f.add_argument('out')
    f.add_argument('--ell'); f.add_argument('--feather', type=float, default=2.5)
    p = sp.add_parser('post'); p.add_argument('inp'); p.add_argument('out')
    p.add_argument('--skin'); p.add_argument('--skin_amt', type=float, default=1.0); p.add_argument('--chroma_pull', type=float, default=0.6)
    p.add_argument('--deterrace', type=float, default=0.75); p.add_argument('--strand', type=int, default=1)
    p.add_argument('--debug')
    a = ap.parse_args()
    cmd_face(a) if a.cmd == 'face' else cmd_post(a)


if __name__ == '__main__':
    main()
