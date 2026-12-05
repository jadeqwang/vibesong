"""bakeoff_sheet.py : one contact sheet of the blockout bake-off -> d/bakeoff_sheet.jpg. Row 0 = turnaround, then one row per model
(aligned renders al_*.png from ov.py, red = skin-mask edge, blue = head-silhouette edge), labelled with scores_tex.json."""
import json, numpy as np
from PIL import Image, ImageDraw, ImageFilter
T = '/home/jade/Documents/vibesong/assets/concepts/charlie_turn_r1/'; V = ['front', 'q34_l', 'q34_r', 'profile_l', 'profile_r', 'back']; C = 360
M = ['hy31_mv6', 'rodin2_mv5', 'tripo_mv4', 'hy31_nocap1']
sh = Image.new('RGB', (C * len(V), C * (len(M) + 1) + 40), (20, 20, 20)); d = ImageDraw.Draw(sh)
d.text((8, 8), 'charlie_r1 blockout bake-off (fal, drawings only). skinB = colour-free face IoU below the drawn brim; sil = head silhouette IoU above chin. hy31_nocap1 front is vs head_front_nocap.', fill=(255, 255, 255))
for j, v in enumerate(V):
    sh.paste(Image.open(T + f'head_{v}.png').convert('RGB').resize((C, C)), (j * C, 40)); d.text((j * C + 6, 46), v, fill=(0, 0, 0))
for i, m in enumerate(M):
    sc = json.load(open(f'eval/{m}/scores_tex.json'))
    for j, v in enumerate(V):
        a = Image.open(f'eval/{m}/al_{v}.png').convert('RGB'); x, y = j * C, 40 + (i + 1) * C
        sh.paste(a.resize((C, C)), (x, y)); s = sc[v]
        t = f"{m} {v}" + (f" yaw{s['yaw']}" if s['yaw'] else '') + f"\nskinB {s['skinB']}  skin {s['skin']}\ncap {s['cap']}  sil {s['sil']}"
        d.rectangle([x, y, x + C, y + 46], fill=(0, 0, 0)); d.text((x + 6, y + 3), t, fill=(255, 255, 0))
sh.save('bakeoff_sheet.jpg', quality=88)
