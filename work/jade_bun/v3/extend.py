#!/usr/bin/env python3
"""extend.py VIEW SRC OUT: slide each painted pencil's cap end along its own axis to the proxy's eraser position
(assets/concepts/jade_turn_r2_bun/proxy/proxy.json views[VIEW][pink|blue].cap_px), refilling the shaft with the painted shaft's
own cross-section. The model keeps the entry point and angle but paints a shorter or longer pencil; this fixes the length only.
Prints the painted vs target cap positions."""
import sys, json, numpy as np
from PIL import Image
from scipy import ndimage
R = "/home/jade/Documents/vibesong"; J = json.load(open(R + "/assets/concepts/jade_turn_r2_bun/proxy/proxy.json"))
v, src, out = sys.argv[1:4]
img = Image.open(src).convert("RGB"); A = np.asarray(img).astype(float)
bgc = np.median(A[:40].reshape(-1, 3), 0)
def pencilish(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; mx, mn = a.max(-1), a.min(-1)
    bg = abs(a - bgc).max(-1) < 16; lum = a @ [0.3, 0.59, 0.11]
    return ~bg & (lum > 85)
rep = {}
for k in ("pink", "blue"):
    V = J["views"][v][k]; cap = np.array(V["cap_px"]); tip = np.array(V["tip_px"]); u = (cap - tip) / np.linalg.norm(cap - tip)
    ang = np.degrees(np.arctan2(u[0], -u[1]))          # rotate image by +ang so that u points straight up
    big = Image.fromarray(A.round().astype(np.uint8))
    rot = np.asarray(big.rotate(ang, resample=Image.BICUBIC, center=tuple(cap), fillcolor=tuple(int(c) for c in bgc))).astype(float)
    cx, cy = int(round(cap[0])), int(round(cap[1]))       # cap stays at its place; the axis is the column cx, going down from cy
    # find the painted pencil column (lateral offset) and its top end, in a band around the axis
    best = None
    for off in range(-24, 25, 2):
        col = rot[max(0, cy - 300):cy + 300, cx + off - 3:cx + off + 4]
        m = pencilish(col).mean(1) > 0.8
        if m.sum() > 20 and (best is None or m.sum() > best[0]): best = (m.sum(), off)
    if best is None: rep[k] = "no painted pencil found"; continue
    off = best[1]; c0 = cx + off
    colm = pencilish(rot[:, c0 - 3:c0 + 4]).mean(1) > 0.8
    # walk up from the hair along the column: topmost contiguous pencil row reachable from below the target cap
    ys = np.nonzero(colm[: cy + 400])[0]
    # contiguous run that contains the most rows
    runs = np.split(ys, np.nonzero(np.diff(ys) > 3)[0] + 1); run = max(runs, key=len)
    ytop, ybot = run[0], run[-1]
    # width of the pencil
    row = pencilish(rot[ytop + 60:ytop + 61, c0 - 30:c0 + 31])[0]
    xs = np.nonzero(row)[0]; hw = (xs.max() - xs.min()) / 2 + 3 if len(xs) else 14
    hw = int(min(max(hw, 10), 22))
    Lc = int(2.3 * 2 * hw)                                 # eraser + ferrule section length
    shift = ytop - cy                                      # >0: painted pencil too short, move its cap up by shift
    rep[k] = {"painted_cap_rot_y": int(ytop), "target_y": cy, "lateral_off_px": off, "moved_px": int(shift)}
    if abs(shift) < 3: continue
    x0, x1 = c0 - hw - 3, c0 + hw + 4
    capsec = rot[ytop - 4:ytop + Lc, x0:x1].copy(); capm = pencilish(capsec)
    shaft = rot[ytop + Lc + 6:ytop + Lc + 18, x0:x1].copy()    # 12 rows of painted shaft
    new = rot.copy(); mask = np.zeros(rot.shape[:2], bool)
    if shift < 0:   # too long: erase the excess (pencil-ish pixels) above the new cap with background
        ex = pencilish(rot[ytop - 6:cy, x0:x1]); reg = new[ytop - 6:cy, x0:x1]; reg[ex] = bgc; mask[ytop - 6:cy, x0:x1] |= ex
    y = cy - 4 + capsec.shape[0]
    while y < ytop + Lc + 6:                                # refill shaft from the new cap down to the old shaft
        n = min(shaft.shape[0], ytop + Lc + 6 - y); sm = pencilish(shaft[:n])
        reg = new[y:y + n, x0:x1]; reg[sm] = shaft[:n][sm]; mask[y:y + n, x0:x1] |= sm; y += n
    reg = new[cy - 4:cy - 4 + capsec.shape[0], x0:x1]; reg[capm] = capsec[capm]; mask[cy - 4:cy - 4 + capsec.shape[0], x0:x1] |= capm
    if shift > 0:   # old cap region below is now covered by shaft; anything of the old cap outside the shaft width is left (same width)
        pass
    # rotate the patch back and composite
    pm = Image.fromarray((ndimage.binary_dilation(mask, iterations=1) * 255).astype(np.uint8)).rotate(-ang, resample=Image.BILINEAR, center=tuple(cap))
    pi = Image.fromarray(new.round().astype(np.uint8)).rotate(-ang, resample=Image.BICUBIC, center=tuple(cap))
    w = np.asarray(pm).astype(float)[..., None] / 255
    A = A * (1 - w) + np.asarray(pi).astype(float) * w
Image.fromarray(A.round().astype(np.uint8)).save(out); print(v, json.dumps(rep))
