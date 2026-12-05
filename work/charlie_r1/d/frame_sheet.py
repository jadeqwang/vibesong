"""frame_sheet.py : check G in the character frame (d/frame_g_h/fr_*.png rendered by tools_d/check_frame.py, no re-alignment) against the
drawings; prints skin IoU (ov.py rules) and saves d/frame_check.jpg (ref | render | 50 % blend)."""
import sys, numpy as np; sys.argv = ['ov', '.', 'tex', '1.27']
from PIL import Image, ImageDraw
T = '/home/jade/Documents/vibesong/assets/concepts/charlie_turn_r1/'
def warm(a):
    a = a.astype(float); R, G, B = a[..., 0], a[..., 1], a[..., 2]; return (R > 140) & (G > 80) & (B > 50) & (R - B > 30) & (R - G > 12), (R - G) / np.maximum(G - B, 1)
rows = []
for g, v, ref, t in [('g_h', 'front', 'head_front', 1.27), ('g_h', 'q34_l', 'head_q34_l', 1.27), ('g_h', 'q34_r', 'head_q34_r', 1.27), ('g_h', 'profile_l', 'head_profile_l', 1.27), ('g_h', 'profile_r', 'head_profile_r', 1.27), ('g_nocap_h', 'front', 'head_front_nocap', 0.0)]:
    r = Image.open(T + ref + '.png').convert('RGB'); a = Image.open(f'frame_{g}/fr_{v}.png').convert('RGB')
    wr, rr = warm(np.asarray(r)); wa, ra = warm(np.asarray(a)); mr = wr & (rr > (1.28 if t else 0)); ma = wa & (ra > t)
    i = (mr & ma).sum() / (mr | ma).sum(); print(g, v, 'skin IoU in frame %.3f' % i)
    row = Image.new('RGB', (3072, 1024)); row.paste(r, (0, 0)); row.paste(a, (1024, 0)); row.paste(Image.blend(r, a, 0.5), (2048, 0))
    d = ImageDraw.Draw(row); d.text((1034, 10), f'{g} {v} skin IoU {i:.3f} (no re-alignment)', fill=(255, 255, 255))
    for x in (2048,):
        d.line([(x, 395), (x + 1024, 395)], fill=(255, 0, 0)); d.line([(x + 513, 0), (x + 513, 1024)], fill=(255, 0, 0))
    rows.append(row.resize((1536, 512)))
sh = Image.new('RGB', (1536, 512 * len(rows)))
for k, rw in enumerate(rows): sh.paste(rw, (0, k * 512))
sh.save('frame_check.jpg', quality=88)
