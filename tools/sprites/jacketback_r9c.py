#!/usr/bin/env python3
"""r9c: Jade jacket BACK fix (on a jadefix_r9b output): bigger pale-blue back dot + RARE EARTH just above the hem.

  jacketback_r9c.py <in.npz> <out.npz>

Jade r9b note: RARE EARTH sat mid-back and the dot was too small. Paper sheet (assets/sheets/party_paper_sheet.png, middle
row back view): the dot fills most of the back width between the shoulder blades (~0.55-0.6 of the torso width), its centre
about half-way down the jacket back; RARE EARTH sits below it, just above the hem band.
r9 390-grid landmarks (back panel): torso between the arms x ~46..96, hem band seam y ~253, jacket bottom y ~243,
collar y ~330. Old dot: d 22 at y 290..312; old text y 280..285.
New: dot d 31 centred (69, 283.5); RARE EARTH (4x6 font at 390, 5x8 at 520) top at y 262 -> bottom ~257 (seam 253).
All in 390 units -> world, so the 390 and 520 grids get the same layout. Projection along +z onto the back surface.
"""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jadefix_r9b as J  # noqa: E402

DOT_C = (69.0, 283.5)
DOT_R = 15.5
TEXT_TOP = 262.0
REGION = ((40, 98), (248, 322))   # back panel area cleaned (x, y) in 390 units


def main(inp, out):
    G = J.Grid(inp)
    k = G.k
    (x0, x1), (y0, y1) = REGION
    ix0, iy0 = G.iidx(J.W([x0, y0, 0]))[:2]
    ix1, iy1 = G.iidx(J.W([x1, y1, 0]))[:2]
    zlim = G.fidx(J.W([0, 0, 40]))[2]
    dep = int(round(4 * k))
    # back surface layer (first voxels from -z) in the region
    tgt = np.zeros(G.occ.shape, bool); layer = np.zeros(G.occ.shape, bool)
    zback = {}
    for x in range(ix0, ix1 + 1):
        for y in range(iy0, iy1 + 1):
            zz = np.nonzero(G.occ[x, y])[0]
            if len(zz) and zz[0] < zlim:
                zback[(x, y)] = zz[0]
                layer[x, y, zz[0]:zz[0] + dep] = True
    rgb = G.rgb.astype(int)
    c = J.cls(G.rgb)
    pale = c['paleblue'] & layer
    dot_col = np.median(G.rgb[pale], 0) if pale.any() else np.array([160, 200, 240])
    ink = layer & (rgb.max(-1) < 70)
    tgt = pale | ink
    sl = (slice(ix0 - 8, ix1 + 9), slice(iy0 - 8, iy1 + 9), slice(0, G.shape[2]))
    good = G.occ[sl] & J.cls(G.rgb[sl])['cream'] & ~tgt[sl]
    J.nconv_fill(G, sl, good, tgt[sl], 2.5 * k)
    # dot
    cxw, cyw = J.W([DOT_C[0], DOT_C[1], 0])[:2]
    dp = max(2, int(round(2 * k)))
    n_dot = 0
    for (x, y), z0 in zback.items():
        wx = (x + 0.5) * G.vs + G.org[0]; wy = (y + 0.5) * G.vs + G.org[1]
        if np.hypot(wx - cxw, wy - cyw) <= DOT_R * J.U:
            # only on jacket-coloured voxels (not the orange arm rings / hair)
            if J.cls(G.rgb[x, y, z0][None])['jacket'][0] or J.cls(G.rgb[x, y, z0][None])['paleblue'][0]:
                G.rgb[x, y, z0:z0 + dp] = dot_col; n_dot += 1
    # text
    font = J.F46 if G.vs > 0.0025 else J.F58
    bm = J.text_bitmap('RARE EARTH', font)
    h, w = bm.shape
    dcx = G.fidx(J.W([DOT_C[0], 0, 0]))[0]
    top = G.iidx(J.W([0, TEXT_TOP, 0]))[1]
    x_left_img = int(round(dcx + (w - 1) / 2))          # back view: image-right = -x
    for r in range(h):
        for cc in range(w):
            if bm[r, cc]:
                x, y = x_left_img - cc, top - r
                zz = np.nonzero(G.occ[x, y])[0]
                G.rgb[x, y, zz[0]:zz[0] + dp] = J.INK
    np.savez_compressed(out, occ=G.occ, rgb=G.rgb, **G.extra)
    print('ok', out, 'dot voxels', n_dot, 'dot col', dot_col, 'cleared', int(tgt.sum()), 'text rows', top - h + 1, top)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
