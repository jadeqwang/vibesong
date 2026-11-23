"""Jade jacket-back canon fix for PixelLab sprites (2026-11-23).

Canon: the back of her cropped white racer jacket has NO orange stripe, only a
big pale-blue dot (RARE EARTH text is illegible at 88px, so it is omitted).
The PixelLab character draws a horizontal orange chest stripe that wraps around
the back. On back-facing frames (north, north-east, north-west) this script:
  1. finds the orange connected component that is the back stripe (the
     widest one near the torso centre; the armband components stay orange),
  2. repaints each of its pixels with the jacket colour directly above it
     (keeps the jacket's own shading),
  3. draws a pale-blue disc centred on the upper back with a one-pixel
     darker rim at the bottom edge for volume.

Usage:  python tools/sprites/jade_back_fix.py <in.png> [<in.png> ...] --out <dir>
        (or --inplace). Writes a red-diff proof next to each output with --proof.
"""
import argparse, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage

DOT = np.array([0x9c, 0xc8, 0xf0, 255], np.uint8)       # pale blue
DOT_RIM = np.array([0x74, 0xa2, 0xd2, 255], np.uint8)   # shade, lower rim
DOT_HI = np.array([0xc4, 0xe0, 0xf8, 255], np.uint8)    # highlight, upper-left


def is_orange(px):
    r, g, b, a = [px[..., i].astype(int) for i in range(4)]
    return (a > 0) & (r > 170) & (g > 50) & (g < 205) & (b < 150) & (r - b > 80) & (r - g > 40)


def is_jacket_white(px):
    r, g, b, a = [px[..., i].astype(int) for i in range(4)]
    return (a > 0) & (r > 140) & (g > 150) & (b > 160) & (abs(r - b) < 60)


def fix(img):
    px = np.array(img.convert("RGBA"))
    h, w = px.shape[:2]
    orange = is_orange(px)
    lab, n = ndimage.label(orange)
    if n == 0:
        return px, None
    opaque = px[..., 3] > 0
    xs = np.where(opaque.any(0))[0]
    cx = (xs.min() + xs.max()) / 2
    comps = {}
    for i in range(1, n + 1):
        ys_i, xs_i = np.where(lab == i)
        # torso band only (pencils above, pant pockets below)
        if h * 0.3 <= ys_i.mean() <= h * 0.5:
            comps[i] = (xs_i.min(), xs_i.max(), ys_i.min(), ys_i.max())
    best, best_w = None, 0
    for i, (x0, x1, y0, y1) in comps.items():
        # back stripe: crosses (or nearly crosses) the body centre, widest wins
        if x0 - 2 <= cx <= x1 + 2 and x1 - x0 + 1 > best_w:
            best, best_w = i, x1 - x0 + 1
    if best is None:
        return px, None
    # merge stripe pieces split by a shading pixel: y-overlap and x-gap <= 2
    members, (bx0, bx1, by0, by1) = {best}, comps[best]
    grew = True
    while grew:
        grew = False
        for i, (x0, x1, y0, y1) in comps.items():
            if i in members or y1 < by0 - 1 or y0 > by1 + 1:
                continue
            if x0 <= bx1 + 3 and x1 >= bx0 - 3:
                members.add(i)
                bx0, bx1, by0, by1 = min(bx0, x0), max(bx1, x1), min(by0, y0), max(by1, y1)
                grew = True
    best_w = bx1 - bx0 + 1
    if best_w < 6:
        return px, None
    out = px.copy()
    ys_s, xs_s = np.where(np.isin(lab, list(members)))
    top = ys_s.min()
    # 2. repaint stripe with the jacket colour above, column by column
    for x in np.unique(xs_s):
        col = ys_s[xs_s == x]
        src_y = col.min() - 1
        while src_y >= 0 and not is_jacket_white(px[src_y, x][None])[0]:
            src_y -= 1
        if src_y < 0:
            continue
        for y in col:
            out[y, x] = px[src_y, x]
    # 3. pale-blue dot centred on the back, a little above the stripe's middle
    stripe_cx = (xs_s.min() + xs_s.max()) / 2
    jacket = is_jacket_white(out)
    r = max(3.0, best_w * 0.30)
    cy = (top + ys_s.max()) / 2 - r * 0.35
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot(xx - stripe_cx, yy - cy)
    disc = (d <= r) & jacket
    out[disc] = DOT
    rim = disc & (d > r - 1.2) & (yy > cy)
    out[rim] = DOT_RIM
    hi = disc & (np.hypot(xx - (stripe_cx - r * 0.35), yy - (cy - r * 0.35)) <= max(1.0, r * 0.25))
    out[hi] = DOT_HI
    return out, best_w


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--out")
    ap.add_argument("--inplace", action="store_true")
    ap.add_argument("--proof", action="store_true")
    a = ap.parse_args()
    for f in a.files:
        img = Image.open(f)
        out, wdt = fix(img)
        if wdt is None:
            print(f"skip (no back stripe found): {f}")
            continue
        dst = f if a.inplace else os.path.join(a.out, os.path.basename(f))
        if a.out:
            os.makedirs(a.out, exist_ok=True)
        Image.fromarray(out).save(dst)
        if a.proof:
            src = np.array(img.convert("RGBA"))
            diff = (src != out).any(-1)
            pr = out.copy()
            pr[diff] = [255, 0, 0, 255]
            Image.fromarray(pr).save(os.path.splitext(dst)[0] + "_proof.png")
        print(f"fixed stripe width {wdt}: {dst}")


if __name__ == "__main__":
    sys.exit(main())
