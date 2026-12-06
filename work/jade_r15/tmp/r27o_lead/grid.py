"""grid.py OUTDIR OUT.jpg SCALE row1,row2 col1,col2 : rows/cols are name fragments; cell = OUTDIR/{row}_{col}.png. crop=x0,y0,x1,y1 optional 6th arg"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
d, o, sc, rows, cols = sys.argv[1:6]; sc = float(sc); rows = rows.split(','); cols = cols.split(',')
crop = tuple(map(int, sys.argv[6].split(','))) if len(sys.argv) > 6 else None
ims = {}
for r in rows:
    for c in cols:
        p = Path(d) / f'{r}_{c}.png'
        if p.exists():
            im = Image.open(p).convert('RGB')
            if crop: im = im.crop(crop)
            ims[r, c] = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
w, h = next(iter(ims.values())).size
G = Image.new('RGB', (len(cols) * w, len(rows) * (h + 14)), (30, 30, 30)); D = ImageDraw.Draw(G)
for i, r in enumerate(rows):
    for j, c in enumerate(cols):
        if (r, c) in ims: G.paste(ims[r, c], (j * w, i * (h + 14) + 14))
        D.text((j * w + 3, i * (h + 14) + 1), f'{r} {c}', fill=(255, 255, 255))
G.save(o, quality=88); print(o, G.size)
