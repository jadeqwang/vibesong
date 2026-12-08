#!/usr/bin/env python3
"""v4 references (drawings only). Per view: the RW origin bun sheet crop and the paper turnaround crop for that angle, with the
eraser colours brought to the one 3D layout used since v2 (front pink L / blue R; back blue L / pink R; 3/4 pink L / blue R;
profile pink on the face side): hue swap inside the eraser band and/or a mirror, as in v2/make_refs.py.
Also pads the v3 view (1024x1280) to 1024x1536 (Codex image_gen returns 2:3 portrait) -> in/base_VIEW.png.
Output: work/jade_bun/v4/in/{rw,pt}_VIEW.png, in/base_VIEW.png"""
import sys, numpy as np
from PIL import Image
sys.path.insert(0, "/home/jade/Documents/vibesong/work/jade_bun/v2")
R = "/home/jade/Documents/vibesong"; O = R + "/work/jade_bun/v4/in"
RW = "/home/jade/Documents/1-music-shipped/rewind-take-two/media/design/jade_bun_two_pencils.png"
PT = R + "/assets/sheets/paper/paper_jade_turnaround.png"
def swap(im, ymax):
    a = np.asarray(im.convert("HSV")).astype(np.int32).copy(); h, s, v = a[..., 0], a[..., 1], a[..., 2]
    top = np.zeros(h.shape, bool); top[:ymax] = True
    pink = top & (s > 40) & (v > 120) & ((h > 225) | (h < 6))
    blue = top & (s > 40) & (v > 120) & (h > 125) & (h < 175)
    h2 = h.copy(); h2[pink] = 148; h2[blue] = 245
    a[..., 0] = h2; a[..., 1] = np.where(blue, (s * 0.8).astype(np.int32), s)
    print("  swap pink", int(pink.sum()), "blue", int(blue.sum()))
    return Image.fromarray(a.astype(np.uint8), "HSV").convert("RGB")
F = Image.FLIP_LEFT_RIGHT
rw = Image.open(RW).convert("RGB"); pt = Image.open(PT).convert("RGB")
up = lambda im, k: im.resize((im.width * k, im.height * k), Image.LANCZOS)
rf = rw.crop((60, 90, 660, 840)); rq = rw.crop((760, 90, 1400, 840)); rp = rw.crop((1440, 90, 2080, 840))
pf = up(pt.crop((270, 60, 510, 360)), 3); pq = up(pt.crop((890, 60, 1170, 360)), 3)
pp = up(pt.crop((1530, 60, 1830, 360)), 3); pb = up(pt.crop((2150, 60, 2450, 360)), 3)
out = {
 "front": (rf, pf), "high_front": (rf, pf),
 "q34_l": (swap(rq, 230), swap(pq, 220)), "q34_r": (rq.transpose(F), pq.transpose(F)),
 "profile_l": (swap(rp, 230), swap(pp, 220)), "profile_r": (swap(rp, 230).transpose(F), swap(pp, 220).transpose(F)),
 "back": (swap(rp, 230), pb.transpose(F)),   # back: paper back mirrored (blue L, pink R); origin profile for the bun mess
}
for v, (a, b) in out.items():
    a.save(f"{O}/rw_{v}.png"); b.save(f"{O}/pt_{v}.png")
    base = Image.open(f"{R}/assets/concepts/jade_turn_r2_bun/head_{v}.png").convert("RGB")
    bg = tuple(int(x) for x in np.median(np.asarray(base)[:40].reshape(-1, 3), 0))
    pad = Image.new("RGB", (1024, 1536), bg); pad.paste(base, (0, 128)); pad.save(f"{O}/base_{v}.png")
print("ok")
