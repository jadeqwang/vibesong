#!/usr/bin/env python3
"""rotfix.py SPEC.json: rotate each pencil's visible UPPER part (eraser cap + shaft down to where it enters the hair) about a pivot
by dtheta degrees (+ = top moves away from the image centre line, i.e. a wider X). Used for the back view, to match the paper
turnaround's wider X (pencils ~45 deg from vertical, crossing at the bun centre). Old pixels: background/hair fill (normalised
Gaussian of the surrounding pixels); the finishing pass repaints. Prints the new cap and entry points for tipfix.py.
-> spec["out"] and spec["out"]_rotmask.png"""
import sys, json, numpy as np
from PIL import Image
from scipy import ndimage
S = json.load(open(sys.argv[1]))
src = np.asarray(Image.open(S["src"]).convert("RGB")).astype(float); out = src.copy()
OLDZ = None; NEWZ = None
Hh, Ww = src.shape[:2]; yy, xx = np.mgrid[0:Hh, 0:Ww].astype(float)
samp = lambda img, X, Y: np.stack([ndimage.map_coordinates(img[..., c], [Y, X], order=1, mode="nearest") for c in range(3)], -1)
rotm = np.zeros((Hh, Ww), bool); newp = []
for p in S["pieces"]:
    cap, ent, pv = (np.array(p[k], float) for k in ("cap", "entry", "pivot")); w = p.get("w", 15)
    d = (ent - cap) / np.linalg.norm(ent - cap); n = np.array([-d[1], d[0]]); Lp = np.linalg.norm(ent - cap)
    s = (xx - cap[0]) * d[0] + (yy - cap[1]) * d[1]; t = (xx - cap[0]) * n[0] + (yy - cap[1]) * n[1]
    band = (s > -26) & (s < Lp + 6) & (abs(t) < w + 9)
    lum = src @ [0.3, 0.59, 0.11]; sat = src.max(2) - src.min(2)
    pen = band & ((sat > 35) | (lum > 150) & (abs(t) < w + 4))         # pencil: coloured, or light (ferrule/cap highlight) near the axis
    bgc = np.median(src[:40].reshape(-1, 3), 0); pen &= ~(abs(src - bgc).max(2) < 10)
    pen = ndimage.binary_dilation(pen, iterations=2) & band
    # rotation: sign so the cap moves away from the vertical through the pivot
    if "align_to" in p:                                    # turn about the pivot so the line cap->align_to point is the new axis
        q = np.array(p["align_to"], float) - cap; th = np.arctan2(q[1], q[0]) - np.arctan2(d[1], d[0])
    else:
        side = np.sign(cap[0] - pv[0]); th = np.radians(p["dtheta_deg"]) * side   # image y down: negative angle turns the top outward on the right
    c, si = np.cos(th), np.sin(th); Rm = np.array([[c, -si], [si, c]])
    rot = lambda q: pv + Rm @ (q - pv)
    ncap, nent = rot(cap), rot(ent)
    good = ~pen; wgt = ndimage.gaussian_filter(good.astype(float), 7)
    fill = np.stack([ndimage.gaussian_filter(out[..., k] * good, 7) for k in range(3)], -1) / np.maximum(wgt, 1e-3)[..., None]
    out[pen] = fill[pen]
    # paste: inverse-map each target pixel
    Ri = Rm.T; X0 = pv[0] + Ri[0, 0] * (xx - pv[0]) + Ri[0, 1] * (yy - pv[1]); Y0 = pv[1] + Ri[1, 0] * (xx - pv[0]) + Ri[1, 1] * (yy - pv[1])
    penf = ndimage.map_coordinates(pen.astype(float), [Y0, X0], order=1) > 0.5
    am = ndimage.gaussian_filter(penf.astype(float), 0.7)
    col = samp(src, X0[penf | (am > 0)], Y0[penf | (am > 0)])
    tgt = np.zeros_like(out); tgt[penf | (am > 0)] = col
    out = out * (1 - am[..., None]) + tgt * am[..., None]
    rotm |= band | penf
    OLDZ = pen if OLDZ is None else OLDZ | pen; NEWZ = (am > 0.3) if NEWZ is None else NEWZ | (am > 0.3)
    newp.append({"name": p.get("name"), "cap": ncap.round(1).tolist(), "entry": nent.round(1).tolist(), "turned_deg": round(float(np.degrees(th)), 1)})
Image.fromarray(out.round().clip(0, 255).astype(np.uint8)).save(S["out"])
np.save(S["out"][:-4] + "_zones.npy", np.stack([OLDZ, NEWZ]))
Image.fromarray((ndimage.binary_dilation(rotm, iterations=12) * 255).astype(np.uint8)).save(S["out"][:-4] + "_rotmask.png")
print(json.dumps(newp))
