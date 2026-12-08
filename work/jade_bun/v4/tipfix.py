#!/usr/bin/env python3
"""tipfix.py SPEC.json: put each pencil's visible LOWER end (the piece coming out under the bun) back on the straight line of its
upper part. Points are read by hand on gridded crops (grid.py), full-frame px:
  cap = eraser centre, entry = where the upper shaft disappears into the hair (cap->entry = the pencil's line),
  base = where the lower piece comes out of the hair, tip = the sharpened point, w = shaft half-width.
The piece keeps its length and its distance from the cap along the pencil; it is resampled (rotated) onto the line. The old piece
is covered with hair copied from beside it (a finishing pass repaints the seams). core: "graphite" recolours the tip core grey
(pink-eraser pencil), "rainbow" leaves it. -> spec["out"] (+ _fixmask.png: old+new piece areas, for the finishing composite)."""
import sys, json, numpy as np
from PIL import Image
from scipy import ndimage
S = json.load(open(sys.argv[1]))
a = np.asarray(Image.open(S["src"]).convert("RGB")).astype(float); src = a.copy(); out = a.copy()
OLDZ = None; NEWZ = None
Hh, Ww = a.shape[:2]; yy, xx = np.mgrid[0:Hh, 0:Ww].astype(float)
fixm = np.zeros((Hh, Ww), bool)
samp = lambda img, X, Y: np.stack([ndimage.map_coordinates(img[..., c], [Y, X], order=1, mode="nearest") for c in range(3)], -1)
for p in S["pieces"]:
    cap, ent, base, tip = (np.array(p[k], float) for k in ("cap", "entry", "base", "tip")); w = p.get("w", 15)
    d = (ent - cap) / np.linalg.norm(ent - cap); nd = np.array([-d[1], d[0]])
    u = (tip - base) / np.linalg.norm(tip - base); nu = np.array([-u[1], u[0]]); L = np.linalg.norm(tip - base)
    Lt = float((tip - cap) @ d); nb = cap + d * (Lt - L); nt = cap + d * Lt
    # old piece band (slightly longer at the base end, where it meets hair)
    s_old = (xx - base[0]) * u[0] + (yy - base[1]) * u[1]; t_old = (xx - base[0]) * nu[0] + (yy - base[1]) * nu[1]
    band_old = (s_old > -14) & (s_old < L + 8) & (abs(t_old) < w + 6)
    lum = src @ [0.3, 0.59, 0.11]; sat = src.max(2) - src.min(2)
    pen_old = band_old & ((lum > 95) | (sat > 70))
    pen_old = ndimage.binary_dilation(pen_old, iterations=3) & band_old
    # cover the old piece: normalised Gaussian fill from the surrounding non-pencil pixels (the finishing pass repaints it)
    pen_old = (band_old & (sat > 40)) | (band_old & (abs(t_old) < w + 2))
    pen_old = ndimage.binary_dilation(pen_old, iterations=3) & band_old
    good = ~pen_old; wgt = ndimage.gaussian_filter(good.astype(float), 7)
    fill = np.stack([ndimage.gaussian_filter(out[..., c] * good, 7) for c in range(3)], -1) / np.maximum(wgt, 1e-3)[..., None]
    out[pen_old] = fill[pen_old]
    # new piece: sample the old piece's pixels in the piece frame
    s_new = (xx - nb[0]) * d[0] + (yy - nb[1]) * d[1]; t_new = (xx - nb[0]) * nd[0] + (yy - nb[1]) * nd[1]
    band_new = (s_new > -8) & (s_new < L + 6) & (abs(t_new) < w + 6)
    X = base[0] + s_new[band_new] * u[0] + t_new[band_new] * nu[0]; Y = base[1] + s_new[band_new] * u[1] + t_new[band_new] * nu[1]
    pix = samp(src, X, Y); pl = pix @ [0.3, 0.59, 0.11]; ps = pix.max(1) - pix.min(1)
    sv, tv = s_new[band_new], t_new[band_new]
    cone = (sv > 0.75 * L) & (np.abs(tv) < (L - sv) * 0.45 + 1.5) & (pl < 150)      # graphite / rainbow core at the point
    alpha = ((ps > 40) | cone).astype(float)
    am = np.zeros((Hh, Ww)); am[band_new] = alpha
    am = ndimage.binary_opening(am > 0.5, iterations=1).astype(float)
    am = ndimage.gaussian_filter(am, 0.8)
    if p.get("core") == "graphite":                       # tip core grey: saturated non-yellow pixels in the last 22% of the piece
        sv = s_new[band_new]; core = (sv > 0.88 * L) & (ps > 35)
        g = np.clip(pl[core] * 0.55 + 20, 40, 120); pix[core] = np.stack([g, g, g * 1.04], -1)
    newimg = np.zeros_like(out); newimg[band_new] = pix
    out = out * (1 - am[..., None]) + newimg * am[..., None]
    fixm |= band_old | band_new
    OLDZ = pen_old if OLDZ is None else OLDZ | pen_old; NEWZ = (am > 0.3) if NEWZ is None else NEWZ | (am > 0.3)
    print("piece moved: base", base.round(), "->", nb.round(), " tip", tip.round(), "->", nt.round(),
          " angle change %.1f deg" % np.degrees(np.arccos(np.clip(u @ d, -1, 1))))
Image.fromarray(out.round().clip(0, 255).astype(np.uint8)).save(S["out"])
np.save(S["out"][:-4] + "_zones.npy", np.stack([OLDZ, NEWZ]))
Image.fromarray((ndimage.binary_dilation(fixm, iterations=12) * 255).astype(np.uint8)).save(S["out"][:-4] + "_fixmask.png")
