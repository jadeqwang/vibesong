"""sheet.py OUT.png IMG... [--rows N] : horizontal (or N-row) montage with filename labels"""
import sys
from PIL import Image, ImageDraw
a = sys.argv[1:]; rows = 1
if '--rows' in a: i = a.index('--rows'); rows = int(a[i + 1]); del a[i:i + 2]
out, fs = a[0], a[1:]
ims = [Image.open(f).convert('RGB') for f in fs]
cols = (len(ims) + rows - 1) // rows
w = max(i.width for i in ims); h = max(i.height for i in ims)
S = Image.new('RGB', (w * cols, (h + 16) * rows), 'white'); d = ImageDraw.Draw(S)
for k, (f, im) in enumerate(zip(fs, ims)):
    x, y = (k % cols) * w, (k // cols) * (h + 16); S.paste(im, (x, y + 16)); d.text((x + 3, y + 2), f.split('/')[-1], fill='black')
S.save(out)
