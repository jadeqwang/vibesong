"""hand_sheet.py SHOTDIR OUT.png : rows = (time, prop), cols = palm/back/thumb/pinky; + body shots row"""
import sys, glob, os, re
from PIL import Image, ImageDraw
d, out = sys.argv[1], sys.argv[2]
fs = sorted(glob.glob(d + '/t*.png'))
rows = {}
for f in fs:
    m = re.match(r't([\d.]+)_(.+)_(palm|back|thumb|pinky|body)\.png', os.path.basename(f))
    if m: rows.setdefault((m.group(1), m.group(2)), {})[m.group(3)] = f
cols = ['palm', 'back', 'thumb', 'pinky']; W = 320
keys = sorted(k for k in rows if k[1] != 'body'); bodies = sorted(k for k in rows if k[1] == 'body')
S = Image.new('RGB', (W * 4, (W + 18) * (len(keys) + 1)), 'white'); dr = ImageDraw.Draw(S)
for r, k in enumerate(keys):
    for c, v in enumerate(cols):
        if v in rows[k]: S.paste(Image.open(rows[k][v]).convert('RGB').resize((W, W)), (c * W, r * (W + 18) + 18))
    dr.text((4, r * (W + 18) + 3), 't=%s  %s   (palm | back | thumb | pinky)' % k, fill='black')
for c, k in enumerate(bodies[:4]):
    S.paste(Image.open(rows[k]['body']).convert('RGB').resize((W, W)), (c * W, len(keys) * (W + 18) + 18)); dr.text((c * W + 4, len(keys) * (W + 18) + 3), 't=%s body' % k[0], fill='black')
S.save(out); print(out)
