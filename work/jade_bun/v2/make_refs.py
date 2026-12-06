#!/usr/bin/env python3
"""Canonical bun references for v2, cropped from the rewind-take-two origin bun sheet (a drawing) and the paper turnaround.
Where the drawing's eraser colours disagree with the one 3D arrangement chosen in BUN_RANGE.md, the two eraser colours are
hue-swapped inside the eraser area only (pink <-> blue), and some crops are mirrored. Output: work/jade_bun/v2/in/canon_*.png"""
import numpy as np
from PIL import Image
RW = "/home/jade/Documents/1-music-shipped/rewind-take-two/media/design/jade_bun_two_pencils.png"
PT = "/home/jade/Documents/vibesong/assets/sheets/paper/paper_jade_turnaround.png"
O = "/home/jade/Documents/vibesong/work/jade_bun/v2/in"
def swap(im, ymax):
    a = np.asarray(im.convert("HSV")).astype(np.int32).copy(); h, s, v = a[..., 0], a[..., 1], a[..., 2]
    top = np.zeros(h.shape, bool); top[:ymax] = True
    pink = top & (s > 40) & (v > 120) & ((h > 225) | (h < 6))
    blue = top & (s > 40) & (v > 120) & (h > 125) & (h < 170)
    h2 = h.copy(); h2[pink] = 148; h2[blue] = 245
    s2 = s.copy(); s2[blue] = np.minimum(255, s[blue] * 0.8).astype(np.int32)
    a[..., 0] = h2; a[..., 1] = s2
    print("swapped px pink", pink.sum(), "blue", blue.sum())
    return Image.fromarray(a.astype(np.uint8), "HSV").convert("RGB")
rw = Image.open(RW).convert("RGB")
front = rw.crop((100, 90, 620, 760)); front.save(f"{O}/canon_front.png")
q = rw.crop((760, 90, 1380, 760)); qs = swap(q, 200)
qs.save(f"{O}/canon_q34_l.png")                                  # face L: pink L, blue R
q.transpose(Image.FLIP_LEFT_RIGHT).save(f"{O}/canon_q34_r.png")  # face R: pink L, blue R
p = rw.crop((1440, 90, 2060, 760)); ps = swap(p, 200)
ps.save(f"{O}/canon_profile_l.png")                              # face L: pink forward (L)
ps.transpose(Image.FLIP_LEFT_RIGHT).save(f"{O}/canon_profile_r.png")  # face R: pink forward (R)
pt = Image.open(PT).convert("RGB")
b = pt.crop((2150, 60, 2450, 360)).transpose(Image.FLIP_LEFT_RIGHT)  # flip: blue L, pink R
b = b.resize((b.width * 2, b.height * 2), Image.LANCZOS); b.save(f"{O}/canon_back.png")
