#!/usr/bin/env python3
"""models r8 (2026-11-24): graft a generated (fal.ai Hunyuan3D) head onto the r7 Jade lattice.

Resamples the head of a mesh2vox voxel figure (engine/out/review/chars3d_r7/gen3d/<name>/vox_390[_clean].npz) into the r7
HEAD SPACE lattice (fine voxel 0.4 design units, voxel centres at (i + 0.5) * 0.4; face plane x ~ 7.6, chin y 76.2, hairline
93.8, +x = facing, +z = the hero's right) and writes a JS data module the engine voxelizes as one primitive
(engine/src/core/heromodels/faces/gen_<tag>.js). Steps: landmarks (face centre column, chin, hairline, face front) found from
the skin on the front surface -> scale = 44 rows / (hairline - chin) -> nearest resample -> keep the head above the chin ->
strip the texture-baked bun pencils + hair tie (non-dark voxels above the hairline; the engine models canon pencils) ->
remove freckle specks (small dark islands on the skin) -> palette (k-means in OKLab, or the clean variant's own palette).

  graft_head.py <gen name> [--clean] [--tag T] [--down]     e.g. graft_head.py hy31_front --tag hyf_raw
  --down: hair-down base (the bun and the hair behind / above the crown are cut away; jade_r7.js adds the long hair)
Writes also engine/out/review/chars3d_r7/face_r8/work/graft_<tag>.png (front / side projections) and graft_<tag>.json.
"""
import argparse, base64, json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parents[2]
GEN = ROOT / 'engine/out/review/chars3d_r7/gen3d'
OUTJS = ROOT / 'engine/src/core/heromodels/faces'
WORK = ROOT / 'engine/out/review/chars3d_r7/face_r8/work'
H = 0.4                                    # engine fine voxel (design units)
CHIN, HAIRLINE, FRONT = 76.2, 93.8, 7.6     # r7 head space contract (jade_r7.js / face32.js)


def oklab(c):
    c = np.asarray(c, np.float64) / 255.0
    l = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    M1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566], [0.0883024619, 0.2817188376, 0.6299787005]])
    M2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099], [0.0259040371, 0.7827717662, -0.8086757660]])
    return np.cbrt(l @ M1.T) @ M2.T


def is_skin(c):
    c = c.astype(int)
    return (c[..., 0] > 140) & (c[..., 0] > c[..., 2] + 25) & (c[..., 1] > 85) & (c[..., 0] - c[..., 1] < 95)


def lum(c):
    return c[..., :3].astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)


def landmarks(occ, rgb):
    """gen voxel-index landmarks: xc (face centre column), chin / hairline (y), front (z of the face surface)."""
    X, Y, Z = occ.shape
    zf = np.where(occ.any(2), Z - 1 - np.argmax(occ[:, :, ::-1], axis=2), -1)          # front-most z per (x, y)
    xs, ys = np.where(zf >= 0)
    fc = rgb[xs, ys, zf[xs, ys]]; sk = is_skin(fc)
    top = ys.max(); band = (ys > top - 0.25 * top) & sk                                  # skin on the front, upper quarter of the figure
    xc = int(np.round(np.median(xs[band])))
    col = zf[xc]; ysk = [y for y in range(Y) if col[y] >= 0 and is_skin(rgb[xc, y, col[y]])]
    ysk = [y for y in ysk if y > top - 0.25 * top]
    hair = max(ysk)                                                                      # top of the skin at the centre column = hairline
    # chin: going down from the eyes, the first big step back of the front surface
    y = hair - 10; chin = None
    while y > hair - 80:
        if col[y] >= 0 and col[y - 2] >= 0 and col[y] - col[y - 2] >= 6: chin = y; break
        y -= 1
    front = float(np.median([col[yy] for yy in range(chin + 4, hair - 4) if col[yy] >= 0]))
    return dict(xc=xc + 0.5, chin=chin + 0.5, hair=hair + 0.5, front=front + 0.5)


def lab2srgb(L):
    M2i = np.linalg.inv(np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099], [0.0259040371, 0.7827717662, -0.8086757660]]))
    M1i = np.linalg.inv(np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566], [0.0883024619, 0.2817188376, 0.6299787005]]))
    l = (L @ M2i.T) ** 3 @ M1i.T; l = np.clip(l, 0, 1)
    return (np.where(l <= 0.0031308, 12.92 * l, 1.055 * l ** (1 / 2.4) - 0.055) * 255).round().clip(0, 255).astype(np.uint8)


def kmeans(X, K, it=25, seed=0):
    rng = np.random.default_rng(seed); C = X[rng.choice(len(X), K, replace=False)]
    for _ in range(it):
        d = ((X[:, None, :] - C[None]) ** 2).sum(-1); a = d.argmin(1)
        for k in range(K):
            m = a == k
            if m.any(): C[k] = X[m].mean(0)
    return C, a


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('name'); ap.add_argument('--clean', action='store_true'); ap.add_argument('--tag'); ap.add_argument('--down', action='store_true')
    ap.add_argument('--k', type=int, default=40); ap.add_argument('--res', default='390')
    ap.add_argument('--flat', action='store_true', help='face plate: flat r7 front plane, colours by front projection (no voxel terraces on the cheeks)')
    ap.add_argument('--flat_w', type=float, default=4.8, help='half width of the flat part of the plate (then a radius-3 corner)')
    ap.add_argument('--scale', type=float, default=0, help='design units per gen voxel (0 = from the face height)')
    ap.add_argument('--hair_lum', type=float, default=70); ap.add_argument('--hair_rb', type=float, default=22)
    ap.add_argument('--nobun', action='store_true', help='no bun logic (Max / Charlie)')
    ap.add_argument('--bun_back', type=float, default=-8.0, help='bun-up: the wedge-tail cut only acts behind this x')
    ap.add_argument('--bun_open', type=int, default=7, help='opening iterations that remove the bun wedge tail')
    ap.add_argument('--skin_tol', type=float, default=0.12, help='OKLab distance from the skin median that counts as skin shading')
    ap.add_argument('--ears', type=float, default=9.4, help='cut skin beyond |z| > this (design units) below y 90; 0 = keep')
    ap.add_argument('--skin', default='#f6cdb0', help='cute skin base: baked shading on the skin is pulled 65%% toward it')
    ap.add_argument('--blush', type=float, default=0.38, help='cheek blush strength (0 = none)')
    # r8b mix (Jade: G's face + white eye whites + mild dimensionality; GS's chin / cheeks OK, its nose too big)
    ap.add_argument('--mix', type=float, default=0, help='r8b: blend the flat plate (0) toward the smoothed generated face surface (1); nose inpainted, tiny modelled nose')
    ap.add_argument('--mix_sigma', type=float, default=1.4, help='r8b: smoothing of the generated surface (design units)')
    ap.add_argument('--nose', type=float, default=0.8, help='r8b: nose tip height above the cheeks (design units)')
    ap.add_argument('--white', default='', help='r8b: eye whites (light, neutral / bluish cells in the eye band) -> this fixed colour, own palette entry')
    ap.add_argument('--box', default='', help='r8 cast: lattice box x0,x1,ytop,zhalf in head space (default -26,14,122,16)')
    ap.add_argument('--freckle_max', type=int, default=6, help='largest dark skin island (voxels) removed as a freckle (Charlie: the gen mouth-corner dots)')
    ap.add_argument('--feat_dy', type=float, default=0, help='r8e (Charlie long face): shift of the hard-coded feature bands (nose, eye whites, blush) in design units')
    ap.add_argument('--hair_floor', type=float, default=0, help='r8f (Jade anime, hair down): keep the generated long hair (dark voxels only) down to this head-space y (0 = cut at the chin as before)')
    ap.add_argument('--hair_ext', type=float, default=0, help='r8f (Jade anime): extend the bottom ends of the kept long hair (behind the face plane, outside the neck column) straight down to about this head-space y, tapered (0 = off)')
    ap.add_argument('--neck_floor', type=float, default=0, help='r8f (Charlie): keep the generated SKIN (jaw underside + neck) down to this head-space y instead of cutting flat at the chin (0 = as before)')
    ap.add_argument('--lm', default='', help='r8 cast (Charlie): landmark override xc,chin,hair,front in gen voxels (auto detection reads his beige cap as skin)')
    a = ap.parse_args(); tag = a.tag or (a.name + ('_clean' if a.clean else '_raw') + ('_down' if a.down else ''))
    V = np.load(GEN / a.name / f"vox_{a.res}{'_clean' if a.clean else ''}.npz")
    occ, rgb = V['occ'], V['rgb']
    if a.lm: L = dict(zip(('xc', 'chin', 'hair', 'front'), map(float, a.lm.split(','))))   # Charlie: explicit landmarks
    else: L = landmarks(occ, rgb)
    k = a.scale or (HAIRLINE - CHIN) / (L['hair'] - L['chin'])                               # design units per gen voxel (--scale: cast-matched)
    # engine lattice box (head space)
    bx = [float(v) for v in a.box.split(',')] if a.box else [-26, 14, 122, 16]                # r8 cast (Max): --box x0,x1,ytop,|z| (default = the original box)
    I = np.arange(int(bx[0] / H), int(bx[1] / H)); J = np.arange(int(min(74.8, a.hair_floor or 74.8, a.neck_floor or 74.8, (a.hair_ext - 3) if a.hair_ext else 74.8) / H), int(bx[2] / H)); Kz = np.arange(int(-bx[3] / H), int(bx[3] / H))
    xe = (I + 0.5) * H; ye = (J + 0.5) * H; ze = (Kz + 0.5) * H
    gx = np.floor(L['xc'] - ze / k).astype(int); gy = np.floor(L['chin'] + (ye - CHIN) / k).astype(int); gz = np.floor(L['front'] + (xe - FRONT) / k).astype(int)
    ok = lambda g, n: (g >= 0) & (g < n)
    E = np.zeros((len(I), len(J), len(Kz)), bool); C = np.zeros(E.shape + (3,), np.uint8)
    ii, jj, kk = np.meshgrid(np.arange(len(I)), np.arange(len(J)), np.arange(len(Kz)), indexing='ij')
    sx, sy, sz = gx[kk], gy[jj], gz[ii]
    m = ok(sx, occ.shape[0]) & ok(sy, occ.shape[1]) & ok(sz, occ.shape[2])
    E[m] = occ[sx[m], sy[m], sz[m]]; C[m] = rgb[sx[m], sy[m], sz[m]]
    ye3 = ye[jj]; xe3 = xe[ii]; ze3 = ze[kk]
    Ci = C.astype(int)
    dark = (lum(C) < a.hair_lum) & ((Ci[..., 0] - Ci[..., 2]) < a.hair_rb)
    if a.hair_floor:   # r8f: below the chin only the hair stays, and only outside the neck / chest column (the engine body takes over there)
        Cl = oklab(C.reshape(-1, 3)).reshape(C.shape)
        hairy = dark & (np.abs(Cl[..., 1]) < 0.03) & (np.abs(Cl[..., 2]) < 0.04)   # neutral near-black (not the black crop top's blue-black? both neutral: column test below)
        col = (np.abs(ze3) < 6.2) & (xe3 > -5.0)                                     # neck + crop-top column in front of the back hair
        E &= (ye3 >= 75.4) | (hairy & ~col & (ye3 >= a.hair_floor)) | ((a.neck_floor > 0) & is_skin(C) & (ye3 >= a.neck_floor))
    else:
        E &= ye3 >= 75.4                                                                     # the head above the chin (neck = engine cone)                    # hair = dark AND not brown / orange (pencil wood, hair tie); Charlie: brown curls allowed
    # bun pencils + hair tie: anything not dark above the hairline band -> gone (hair tie pockets refilled with hair below)
    pen = E & ~dark & (ye3 > HAIRLINE - 0.4) & ~is_skin(C)
    pen |= E & ~dark & ~is_skin(C) & (ye3 > 88) & (xe3 < 2)
    pen |= E & ~dark & (ye3 > HAIRLINE + 1.6)                                              # pencil wood / caps can pass as skin: none above the forehead
    pen |= E & ~is_skin(C) & (ye3 < 78.5) & ~(dark & (a.hair_floor > 0) & ((np.abs(ze3) >= 6.2) | (xe3 <= -5.0)))   # collar / headphones / top under the chin (r8f: not the hair)
    ear = E & (np.abs(ze3) > 7.6) & (ye3 > 79.5) & (ye3 < 89.5) & (xe3 > -3.5) & (xe3 < 3.5) & ~dark
    C[ear] = np.median(C[E & is_skin(C) & (xe3 > 5)], 0).astype(np.uint8)          # ears: skin, not the dark brown of the texture
    if not a.down and not a.nobun:   # the generated bun's wedge tail at the back: thin protrusions behind the head go (morphological opening)
        hb = E & (ye3 > 97.0); op = ndi.binary_opening(hb, structure=np.ones((3, 3, 3)), iterations=a.bun_open)
        pen |= hb & ~op & (xe3 < a.bun_back)
    pen |= E & (ye3 < 79.5) & (xe3 < 2.5) & ~(dark & (a.hair_floor > 0)) & ~((a.neck_floor > 0) & is_skin(C))                   # nape: hair ends / collar behind the jaw (the engine neck + collar take over)
    if a.ears: pen |= E & is_skin(C) & (np.abs(ze3) > a.ears) & (ye3 < 90) & (xe3 < 4)       # smaller ears (the generated ones stick out)
    E &= ~pen
    lab, n = ndi.label(E); sizes = ndi.sum(E, lab, range(1, n + 1)); E = lab == (1 + int(np.argmax(sizes)))
    hairc = np.median(C[E & dark], axis=0).astype(np.uint8)
    cl = ndi.binary_closing(E, iterations=3) & ~E & (ye3 > HAIRLINE - 2)                  # refill the hair-tie groove / pencil holes with hair
    E |= cl; C[cl] = hairc
    if a.hair_floor:   # r8f: pale texture specks on the crown / part (scalp highlight) -> hair
        sc = E & is_skin(C) & (ye3 > HAIRLINE + 0.8) & ~((xe3 > 4.0) & (np.abs(ze3) < 4.4)); C[sc] = hairc
    if a.hair_ext and a.hair_floor:   # r8f: long hair past the shoulders (the generated bust ends near the shoulder line)
        flare = E & dark & (ye3 < 74.0) & ((xe3 < -13.2) | (np.abs(ze3) > 11.0)); E &= ~flare      # the bust's hair flares out over the shoulders: back into a curtain envelope
        hairE = E & dark & (ye3 < 80.0) & ~((np.abs(ze3) < 6.2) & (xe3 > -5.0)) & (xe3 < -4.0)
        jlow = np.where(hairE.any(1), np.argmax(hairE, axis=1), -1)                         # lowest hair row per (i, k)
        jf = int(jlow[jlow >= 0].min()) if (jlow >= 0).any() else 0                          # the bust cut-off row
        foot = ndi.binary_closing(hairE[:, jf:jf + 10, :].any(1), structure=np.ones((3, 3)), iterations=2)   # the curtain's footprint just above the cut-off (no gaps)
        for i2 in range(foot.shape[0]):   # a continuous curtain across the back (no gap down the middle)
            kk = np.where(foot[i2])[0]
            if len(kk) and xe[i2] < -7.0: foot[i2, kk.min():kk.max() + 1] = True
        cfill = C[:, jf:jf + 10, :][np.broadcast_to(hairE[:, jf:jf + 10, :], C[:, jf:jf + 10, :].shape[:3])].reshape(-1, 3) if hairE[:, jf:jf + 10, :].any() else np.array([hairc])
        hc2 = np.median(cfill, 0).astype(np.uint8)
        for i2, k2 in zip(*np.where(foot)):
            if jlow[i2, k2] < 0 or jlow[i2, k2] > jf + 10: jlow[i2, k2] = jf + 10; C[i2, jf + 10, k2] = hc2; E[i2, jf:jf + 11, k2] = True; C[i2, jf:jf + 11, k2] = hc2
        for i2, k2 in zip(*np.where(foot & (jlow >= 0))):
            z = ze[k2]; xx = xe[i2]
            yend = a.hair_ext + 5.0 * (abs(z) / 10.0) ** 2 + 1.2 * np.sin(1.7 * z + 0.6 * xx) + (2.0 if xx > -4 else 0)   # U-shaped, a little layered; front strands shorter
            j_end = max(0, int(np.floor(yend / H)) - int(J[0]))
            if j_end < jlow[i2, k2]: E[i2, j_end:jlow[i2, k2], k2] = True; C[i2, j_end:jlow[i2, k2], k2] = C[i2, jlow[i2, k2], k2]
    if a.down:   # hair-down base: cut the bun and the updo's top-back volume; jade_r7.js (hairDown8) adds the loose hair around this
        cut = E & ~is_skin(C) & ((xe3 < -3.0) & (ye3 > 92.0) | (ye3 > 99.0))
        env = ((xe3 + 1.2) / 9.4) ** 2 + ((ye3 - 92.0) / 9.7) ** 2 + (ze3 / 10.6) ** 2           # the hair-down cap (jade_r7.js hairDown8): no updo hair outside it
        cut |= E & ~is_skin(C) & (env > 1.0) & (ye3 > 86.0) & ~((xe3 > 2.6) & (ye3 < 96.0))
        E &= ~cut
        lab, n = ndi.label(E); sizes = ndi.sum(E, lab, range(1, n + 1)); E = lab == (1 + int(np.argmax(sizes)))
    E = ndi.binary_fill_holes(E)
    # surface + colour fill for interior voxels (nearest surface colour)
    surf = E & ~ndi.binary_erosion(E)
    ind = ndi.distance_transform_edt(~(surf), return_distances=False, return_indices=True)
    C = C[ind[0], ind[1], ind[2]]
    if a.flat or a.mix:   # face plate: the face's front surface becomes the r7 flat plane (x 7.6, rounded side corners), coloured by front projection
        nxI = E.shape[0]; hit = E.any(0); fi = np.where(hit, nxI - 1 - np.argmax(E[::-1], 0), -1)          # front-most i per (j, k)
        fx = np.where(fi >= 0, xe[np.maximum(fi, 0)], -99)
        az = np.abs(ze)[None, :]
        xt = FRONT - np.where(az > a.flat_w, 3.0 - np.sqrt(np.maximum(0, 9 - (az - a.flat_w) ** 2)), 0) * 1.0   # target front x per column
        yy = ye[:, None]; xt = xt - 2.4 * np.clip((79.4 - yy) / 3.2, 0, 1) ** 2                             # the chin rounds back under the jaw (no box jaw in profile)
        xt = np.broadcast_to(xt, fx.shape)
        skc = C[E & is_skin(C) & (xe3 > 5)]; skin_med = np.median(oklab(skc), 0); skin_c = np.median(skc, 0).astype(np.uint8)
        face = (fx > 3.0) & (ye[:, None] >= CHIN - 0.2) & (ye[:, None] < HAIRLINE + 3.0) & (xt > 4.2)
        if a.mix:   # r8b: gentle sculpt = the generated surface's chin / cheek shape, smoothed (no voxel terraces, no sockets), its nose
            # inpainted from the cheeks beside it, then a small low modelled nose; blended with the flat plate by --mix
            zz = ze[None, :] + 0 * yy; S = np.where(face, fx, np.nan)
            nz_ = face & (np.abs(zz) < 2.4) & (yy > 79.6 + a.feat_dy) & (yy < 87.0 + a.feat_dy)                                            # the generated nose + bridge
            for jj2 in np.where(nz_.any(1))[0]:
                side = face[jj2] & (np.abs(ze) >= 2.4) & (np.abs(ze) < 3.4)
                if side.any(): S[jj2, nz_[jj2]] = np.median(fx[jj2, side])
            w = np.isfinite(S).astype(float); S0 = np.where(w > 0, S, 0)
            sg = a.mix_sigma / H
            Ss = ndi.gaussian_filter(S0, sg) / np.maximum(ndi.gaussian_filter(w, sg), 1e-3)
            kc = int(np.argmin(np.abs(ze)))                                                                          # no sockets: each row falls off monotonically from the centre
            for jj2 in range(Ss.shape[0]):
                for kk2 in range(kc + 1, Ss.shape[1]): Ss[jj2, kk2] = min(Ss[jj2, kk2], Ss[jj2, kk2 - 1])
                for kk2 in range(kc - 1, -1, -1): Ss[jj2, kk2] = min(Ss[jj2, kk2], Ss[jj2, kk2 + 1])
            nose = a.nose * np.exp(-((yy - 81.9 - a.feat_dy) / 0.85) ** 2 - (zz / 0.8) ** 2) \
                + 0.22 * a.nose * np.exp(-(zz / 0.6) ** 2) * np.clip((yy - 81.9 - a.feat_dy) / 1.0, 0, 1) * np.clip((86.0 + a.feat_dy - yy) / 2.0, 0, 1)   # tip + barely-there bridge
            xt = np.where(face, (1 - a.mix) * xt + a.mix * Ss + nose, xt)
            face = face & (xt > 3.4)
        colF = C[np.maximum(fi, 0), np.arange(len(J))[:, None], np.arange(len(Kz))[None, :]]
        for (jj2, kk2) in zip(*np.where(face)):
            i_t = int(np.floor(xt[jj2, kk2] / H - 0.5)) - int(I[0])                               # lattice i whose centre is just inside the plane
            col = E[:, jj2, kk2]; c = colF[jj2, kk2]
            col[i_t + 1:] = False
            lo = min(fi[jj2, kk2], i_t) - 2
            col[max(lo, 0):i_t + 1] = True
            # only the front-most voxel carries the front colour; the ones behind it (seen on the plate's side corners) take a
            # plain skin / hair fill, so features never smear into streaks along the depth axis at 3/4
            fill = c if (is_skin(c[None])[0] and np.sqrt(((oklab(c[None]) - skin_med) ** 2).sum()) < 0.12) or lum(c[None])[0] < 45 else skin_c
            if a.mix and is_skin(c[None])[0]: fill = c   # r8b: the sculpt's step sides show the column's own skin tone (blush / shade), not a stripe of the median
            C[max(lo, 0):i_t, jj2, kk2] = fill
            C[i_t, jj2, kk2] = c
        jn = np.where((ye > 81.0) & (ye < 82.4))[0]; kn = np.where(np.abs(ze) < 0.5)[0]            # a small nose tip, 1 voxel proud (as r7)
        i_n = int(np.floor(FRONT / H - 0.5)) - int(I[0]) + 1
        for jj2 in jn if not a.mix else []:
            for kk2 in kn: E[i_n, jj2, kk2] = True; C[i_n, jj2, kk2] = C[i_n - 1, jj2, kk2]
        surf = E & ~ndi.binary_erosion(E)
    if a.hair_floor:   # r8f: the face plate's skin fill reaches the temples under the generated fringe (pale dashes at the crown in 3/4) -> hair
        tm = E & is_skin(C) & (ye3 > HAIRLINE + 0.8) & (np.abs(ze3) > 4.4); C[tm] = hairc
    # freckles: small dark islands on the skin (<= 6 voxels), recoloured with the local skin median
    sk = surf & is_skin(C)
    Ls = lum(C).astype(np.float32); Lsk = np.where(sk, Ls, 0); wsk = sk.astype(np.float32)
    mean = ndi.uniform_filter(Lsk, 5) / np.maximum(ndi.uniform_filter(wsk, 5), 1e-3)
    near_skin = ndi.uniform_filter(wsk, 5) > 0.25
    spot = surf & near_skin & (Ls < mean - 22) & (ye3 > 77) & (ye3 < HAIRLINE + 0.5)
    lab, n = ndi.label(spot, structure=np.ones((3, 3, 3)))
    sizes = ndi.sum(spot, lab, range(1, n + 1)); small = np.isin(lab, 1 + np.where(sizes <= a.freckle_max)[0]) & spot
    skin_only = sk & ~small
    ind = ndi.distance_transform_edt(~skin_only, return_distances=False, return_indices=True)
    C[small] = C[ind[0], ind[1], ind[2]][small]
    nfreck = int(n - (sizes > 6).sum())
    # cute skin pass: the texture's baked shading (nose / cheek shadows, a tan) is pulled toward one bright base skin; features
    # (lips, brows, lashes, eyes) are further than 0.09 OKLab from the skin median and stay; then a soft blush on both cheeks
    if a.skin and not a.clean:
        sk = surf & is_skin(C); Lk = oklab(C[sk]); med = np.median(Lk, 0); near = np.sqrt(((Lk - med) ** 2).sum(1)) < a.skin_tol
        base = oklab(np.array([[int(a.skin[i:i + 2], 16) for i in (1, 3, 5)]]))[0]
        Lk[near] = Lk[near] + 0.65 * (base - Lk[near])
        idx_sk = np.argwhere(sk)[near]; C2 = lab2srgb(Lk[near]); C[idx_sk[:, 0], idx_sk[:, 1], idx_sk[:, 2]] = C2
        if a.blush > 0:
            ey = 84.0 + a.feat_dy; bz = 5.6
            e = ((ye3 - ey) / 0.9) ** 2 + ((np.abs(ze3) - bz) / 1.7) ** 2
            bl = surf & is_skin(C) & (xe3 > 2.5) & (e < 1)
            w = (a.blush * np.clip(1.2 - e[bl], 0, 1))[:, None]
            C[bl] = (C[bl] * (1 - w) + np.array([240, 150, 140]) * w).astype(np.uint8)
    # palette
    if a.clean and 'palette' in V.files:
        pal = V['palette'].astype(np.float64); P = oklab(pal); X = oklab(C[surf])
        idx = ((X[:, None] - P[None]) ** 2).sum(-1).argmin(1)
    else:
        X = oklab(C[surf]); rng = np.random.default_rng(1); sub = X[rng.choice(len(X), min(len(X), 40000), replace=False)]
        Pc, _ = kmeans(sub, a.k); idx = ((X[:, None] - Pc[None]) ** 2).sum(-1).argmin(1)
        pal = np.array([C[surf][idx == q].mean(0) if (idx == q).any() else [0, 0, 0] for q in range(a.k)])
    if a.skin and a.clean:   # clean: the same pull on the palette's skin entries, blush as one extra entry
        pl = oklab(pal); skq = is_skin(pal.astype(np.uint8)); med = np.median(oklab(C[surf & is_skin(C)]), 0)
        base = oklab(np.array([[int(a.skin[i:i + 2], 16) for i in (1, 3, 5)]]))[0]
        for q in np.where(skq & (np.sqrt(((pl - med) ** 2).sum(1)) < a.skin_tol))[0]: pal[q] = lab2srgb((pl[q] + 0.65 * (base - pl[q]))[None])[0]
        if a.blush > 0:
            e = ((ye3 - 84.0 - a.feat_dy) / 0.9) ** 2 + ((np.abs(ze3) - 5.6) / 1.7) ** 2
            bl = (e < 0.8) & (xe3 > 2.5)
            bsel = bl[surf] & skq[idx]
            pal = np.vstack([pal, (np.array([int(a.skin[i:i + 2], 16) for i in (1, 3, 5)]) * (1 - a.blush) + np.array([240, 150, 140]) * a.blush)[None]])
            idx = np.where(bsel, len(pal) - 1, idx)
    nwhite = 0
    if a.white:   # r8b: eye whites read WHITE (G's were grey-blue and lit to skin-ish): light, neutral / cool cells in the eye band
        Lw = oklab(C[surf]); ys, xs_, zs = ye3[surf], xe3[surf], ze3[surf]
        scl = (Lw[:, 0] > 0.6) & (np.abs(Lw[:, 1]) < 0.025) & (Lw[:, 2] < 0.015) & (ys > 81.0 + a.feat_dy) & (ys < 87.5 + a.feat_dy) & (np.abs(zs) > 0.6) & (np.abs(zs) < 7.8) & (xs_ > 3.0)
        pal = np.vstack([pal, np.array([int(a.white[i:i + 2], 16) for i in (1, 3, 5)])[None]]); idx = np.where(scl, len(pal) - 1, idx); nwhite = int(scl.sum())
    Q = np.zeros(E.shape, np.int32); Q[surf] = idx + 1
    ind = ndi.distance_transform_edt(Q == 0, return_distances=False, return_indices=True)
    Q = np.where(E, Q[ind[0], ind[1], ind[2]], 0)
    used = sorted(set(np.unique(Q)) - {0}); remap = np.zeros(Q.max() + 1, np.int32)
    for q, u in enumerate(used): remap[u] = q + 1
    Q = remap[Q]; pal = pal[np.array(used) - 1].clip(0, 255).astype(np.uint8)
    hexes = ['#%02x%02x%02x' % tuple(p) for p in pal]
    hairIdx = [q for q, p in enumerate(pal) if lum(p[None])[0] < 70]
    # bun centre (pencils): dark mass above y 96, behind x 2
    bm = E & (ye3 > 105.5) & (xe3 < 2)                                                   # the bun = the hair mass above the crown
    bun = [float(xe3[bm].mean()), float(ye3[bm].mean()), 0.0] if bm.any() else None
    top = float(ye3[E].max()) + H / 2
    hb = E & (ye3 > HAIRLINE - 1.0)                                                        # head box above the brows (cast: Charlie's cap fit)
    hairbox = [float(xe3[hb].min()), float(xe3[hb].max()), float(np.abs(ze3[hb]).max())] if hb.any() else None
    # export (n = i + nx * (j + ny * k), sdf.js order)
    nx, ny, nz = E.shape
    flat = np.transpose(Q, (2, 1, 0)).reshape(-1).astype(np.int32)
    runs = []; v0 = flat[0]; c0 = 0
    for v in flat:
        if v == v0 and c0 < 255: c0 += 1; continue
        runs += [v0, c0]; v0, c0 = v, 1
    runs += [v0, c0]
    b64 = base64.b64encode(np.array(runs, np.uint8).tobytes()).decode()
    meta = dict(tag=tag, src=f"{a.name}/vox_{a.res}{'_clean' if a.clean else ''}", down=a.down, h=H, i0=int(I[0]), j0=int(J[0]), k0=int(Kz[0]), nx=nx, ny=ny, nz=nz,
                palette=hexes, hair=hairIdx, bun=bun, top=top, hairbox=hairbox, scale=k, landmarks=L, freckles_removed=nfreck, voxels=int(E.sum()), white=a.white or None, white_cells=nwhite, mix=a.mix)
    OUTJS.mkdir(parents=True, exist_ok=True)
    (OUTJS / f'gen_{tag}.js').write_text('// generated by tools/sprites/graft_head.py (models r8): grafted head lattice, RLE (value, run) bytes, value 0 = empty, q = palette[q - 1]\nexport default ' + json.dumps({**meta, 'rle': b64}) + ';\n')
    WORK.mkdir(parents=True, exist_ok=True); json.dump(meta, open(WORK / f'graft_{tag}.json', 'w'), indent=1)
    np.savez_compressed(WORK / f'graft_{tag}.npz', Q=Q.astype(np.uint8), pal=pal, i0=meta['i0'], j0=meta['j0'], k0=meta['k0'])   # for genface_states.py
    # quick projections: front (looking -x) and side (looking -z)
    def proj(axis):
        A = np.moveaxis(Q, axis, -1); hit = A > 0; d = np.where(hit.any(-1), A.shape[-1] - 1 - np.argmax(hit[..., ::-1], -1), -1)
        img = np.full(d.shape + (3,), 60, np.uint8); m = d >= 0
        img[m] = pal[np.take_along_axis(A, np.maximum(d, 0)[..., None], -1)[..., 0][m] - 1]
        return img
    f = proj(0)[::-1, ::-1]                           # front: rows = y (top first), image-left = +z
    s = proj(2).transpose(1, 0, 2)[::-1]              # side (from her right, +z): rows = y, cols = x (front to the right)
    f = Image.fromarray(np.ascontiguousarray(f)).resize((f.shape[1] * 8, f.shape[0] * 8), Image.NEAREST)
    s = Image.fromarray(np.ascontiguousarray(s)).resize((s.shape[1] * 8, s.shape[0] * 8), Image.NEAREST)
    o = Image.new('RGB', (f.width + s.width + 20, max(f.height, s.height)), (40, 40, 48)); o.paste(f, (0, 0)); o.paste(s, (f.width + 20, 0)); o.save(WORK / f'graft_{tag}.png')
    print(json.dumps({k2: meta[k2] for k2 in ('tag', 'scale', 'landmarks', 'bun', 'top', 'freckles_removed', 'voxels', 'white_cells')}), len(hexes), 'colours', len(b64) // 1024, 'KB')


if __name__ == '__main__':
    main()
