#!/usr/bin/env python3
"""r9d: jadefix_r9b with two changes for the Meshy-retextured P1 (same CLI: jadefix_r9d.py <in> <out> [--debug DIR]).
1. fix_back: the retexture (front style image only) paints no back dot -> skip the r9b lettering step when there is no pale-blue
   dot (jacketback_r9c.py lays the dot + RARE EARTH afterwards anyway, with its default dot colour).
2. fix_patch: the ring + ink are painted deeper (ring_depth, default 3 x the 390 unit) where the arm surface turns away,
   so the steep walls at the patch's front edge show the black ring instead of band orange/cream (critique: jagged left edge).
"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import jadefix_r9b as J  # noqa: E402

_fix_back = J.fix_back
PATCH_YAW = 280.0


def fix_back(G, dbg):
    sl = G.box(J.W([36, 280, -2]), J.W([102, 325, 40]))
    if not (G.occ[sl] & J.cls(G.rgb[sl])['paleblue']).any():
        dbg['back_dot'] = 'none (retexture) -> left to jacketback_r9c'
        return
    _fix_back(G, dbg)


def fix_patch(G, arms, dbg):
    c0, u, R, s_c = arms[1]
    Pc = c0 + s_c * u
    n = np.array([np.cos(np.radians(6)), 0, np.sin(np.radians(6))])
    n -= (n @ u) * u; n /= np.linalg.norm(n)
    p = Pc.copy()
    for _ in range(400):
        q = p + n * 0.5 * G.vs
        if not G.occ[tuple(G.iidx(q))]:
            break
        p = q
    S = G.iidx(p)
    rp = 0.42 * (2 * R) / G.vs
    ring_w = 1.0 if G.k > 0.9 else 1.6 * G.k
    disc, ring, ink, fsz, lines = J.patch_bitmap(rp, ring_w)
    nn = disc.shape[0]; cc = nn // 2
    # r9d: rays cast along the PATCH close-up's view direction (yaw 280: from her left, 10 deg to the front) instead of
    # straight +x columns, so the circle stays round where the sleeve surface steps (the r9c jog at the band edge)
    dring = max(2, int(round(3 * G.k)))
    t = np.radians(PATCH_YAW)
    dvec = np.array([-np.sin(t), 0.0, np.cos(t)])          # towards the camera
    uvec = np.array([np.cos(t), 0.0, np.sin(t)])           # image-right
    Sw = (S + 0.5) * G.vs + G.org
    xa = G.iidx(Pc)[0]
    # every surface voxel on the outer half of the arm near the patch is projected into the close-up's image plane and
    # takes the bitmap colour at that point (walls included, so the outline cannot jog or show band orange through it)
    from scipy import ndimage as ndi
    h = nn // 2 + 3
    sl = (slice(xa, G.shape[0]), slice(S[1] - h, S[1] + h + 1), slice(S[2] - h - 4, S[2] + h + 5))
    occ = G.occ[sl]
    surf = occ & ~ndi.binary_erosion(occ, border_value=1)
    ii = np.argwhere(surf) + [q.start for q in sl]
    P = (ii + 0.5) * G.vs + G.org - Sw
    fk = (P @ uvec) / G.vs; fr = -P[:, 1] / G.vs                 # continuous image coords about the centre
    rad = np.hypot(fk, fr)
    kk = np.round(cc + fk).astype(int); rr = np.round(cc + fr).astype(int)
    inside = rad <= rp + 0.5 + 0.7                                 # outline radius tested continuously (no rounding gaps)
    ringc = inside & (rad >= rp + 0.5 - ring_w - 0.2)
    okb = (kk >= 0) & (kk < nn) & (rr >= 0) & (rr < nn)
    inkc = np.zeros(len(ii), bool)
    inkc[okb] = ink[rr[okb], kk[okb]]
    dark = inside & (ringc | inkc)
    white = inside & ~dark
    G.rgb[ii[dark, 0], ii[dark, 1], ii[dark, 2]] = J.INK
    G.rgb[ii[white, 0], ii[white, 1], ii[white, 2]] = J.PATCH_WHITE
    dbg['patch'] = dict(centre_idx=S.tolist(), diam_vox=int(nn), font=fsz, lines=list(lines), ring_depth=dring)


J.fix_back = fix_back
J.fix_patch = fix_patch

if __name__ == '__main__':
    J.main()
