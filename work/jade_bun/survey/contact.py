#!/usr/bin/env python3
"""Survey of every existing drawing of Jade with the bun + two pencils: crop each head, save a thumbnail per
depiction to assets/concepts/jade_turn_r2_bun/survey/, and a labelled contact sheet survey_contact.jpg."""
import os
from PIL import Image, ImageDraw
V = "/home/jade/Documents/vibesong"; RW = "/home/jade/Documents/1-music-shipped/rewind-take-two"
OUT = V + "/assets/concepts/jade_turn_r2_bun/survey"
NN = Image.NEAREST
# id, label, file, crop box (orig px), resample
S = [
 ("rw_bun_front", "RW origin bun sheet: front", RW + "/media/design/jade_bun_two_pencils.png", (100, 90, 620, 760), None),
 ("rw_bun_q34", "RW origin bun sheet: 3/4", RW + "/media/design/jade_bun_two_pencils.png", (760, 90, 1380, 760), None),
 ("rw_bun_profile", "RW origin bun sheet: profile", RW + "/media/design/jade_bun_two_pencils.png", (1440, 90, 2060, 760), None),
 ("rw_turn_profile", "RW canon turnaround: profile (1 pencil)", RW + "/media/design/jade_canon_turnaround.png", (870, 20, 1040, 180), None),
 ("rw_turn_back", "RW canon turnaround: back (1 pencil)", RW + "/media/design/jade_canon_turnaround.png", (1240, 20, 1400, 180), None),
 ("rw_expr_smirk", "RW expressions (smirk)", RW + "/media/design/jade_expressions.png", (650, 110, 930, 420), None),
 ("rw_V2f3", "RW shot V2f3 (rear 3/4, in video)", RW + "/media/shots/V2f3/kf_wide_b_fix.jpg", (20, 80, 820, 900), None),
 ("rw_G1", "RW shot G1 kf_v3_a (3/4, in video)", RW + "/media/shots/G1/kf_v3_a.jpg", (1480, 20, 1820, 380), None),
 ("paper_front", "paper turnaround: front", V + "/assets/sheets/paper/paper_jade_turnaround.png", (280, 70, 500, 330), None),
 ("paper_q34", "paper turnaround: 3/4", V + "/assets/sheets/paper/paper_jade_turnaround.png", (900, 70, 1160, 330), None),
 ("paper_profile", "paper turnaround: profile", V + "/assets/sheets/paper/paper_jade_turnaround.png", (1540, 70, 1820, 330), None),
 ("paper_back", "paper turnaround: back", V + "/assets/sheets/paper/paper_jade_turnaround.png", (2180, 70, 2420, 330), None),
 ("expr_front", "paper expressions: front", V + "/assets/sheets/paper/paper_expr_jade.png", (290, 20, 770, 600), None),
 ("expr_q34", "paper expressions: 3/4", V + "/assets/sheets/paper/paper_expr_jade.png", (1120, 20, 1680, 600), None),
 ("jade2_front", "jade2 paper heads: front", V + "/assets/sheets/refs/jade2_paper_heads.jpg", (120, 20, 420, 400), None),
 ("jade2_q34", "jade2 paper heads: 3/4", V + "/assets/sheets/refs/jade2_paper_heads.jpg", (740, 20, 1080, 400), None),
 ("k10", "keyframe k10 bridge paper", V + "/keyframes/concepts/k10_bridge_paper.png", (1180, 0, 1680, 440), None),
 ("spr_idle", "sprite jade_idle_hi f0", V + "/assets/sprites/jade_idle_hi.png", (0, 0, 72, 50), NN),
 ("spr_back", "sprite jade_back_hi", V + "/assets/sprites/jade_back_hi.png", (0, 0, 72, 50), NN),
 ("spr_portrait", "sprite portrait_jade", V + "/assets/sprites/portrait_jade.png", (0, 0, 32, 32), NN),
 ("v1_front", "v1 (rejected): front", V + "/assets/concepts/jade_turn_r2_bun/v1/head_front.png", (150, 60, 870, 980), None),
 ("v1_profile_l", "v1 (rejected): profile", V + "/assets/concepts/jade_turn_r2_bun/v1/head_profile_l.png", (150, 60, 1000, 980), None),
]
os.makedirs(OUT, exist_ok=True)
TH = 300; tiles = []
for sid, lab, f, box, rs in S:
    if not os.path.exists(f):
        f = f.replace("/v1/", "/")
    im = Image.open(f).convert("RGB")
    if box: im = im.crop(box)
    w = max(1, round(im.width * TH / im.height))
    t = im.resize((w, TH), rs or Image.LANCZOS)
    t.save(f"{OUT}/{sid}.jpg", quality=90)
    tiles.append((lab, t))
cols, cw = 6, 330
rows = (len(tiles) + cols - 1) // cols
W = Image.new("RGB", (cols * cw, rows * (TH + 30)), "white"); d = ImageDraw.Draw(W)
for k, (lab, t) in enumerate(tiles):
    x, y = (k % cols) * cw, (k // cols) * (TH + 30)
    if t.width > cw - 10: t = t.crop(((t.width - cw + 10) // 2, 0, (t.width + cw - 10) // 2, TH))
    W.paste(t, (x + (cw - t.width) // 2, y)); d.text((x + 4, y + TH + 8), lab, fill=(0, 0, 0))
W.save(f"{OUT}/../survey_contact.jpg", quality=88); print(W.size)
