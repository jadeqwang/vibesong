"""tile.py OUT.jpg COLS img1 [img2 ...] : contact sheet with file-name labels (PIL)."""
import sys, os
from PIL import Image, ImageDraw
out, cols, ims = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
I = [Image.open(p).convert('RGB') for p in ims]; w, h = I[0].size
S = Image.new('RGB', (w * cols, (h + 22) * ((len(I) + cols - 1) // cols)), (30, 30, 34)); d = ImageDraw.Draw(S)
for k, (im, p) in enumerate(zip(I, ims)):
    x, y = (k % cols) * w, (k // cols) * (h + 22); S.paste(im.resize((w, h)), (x, y + 22))
    d.text((x + 6, y + 5), os.path.splitext(os.path.basename(p))[0], fill=(230, 230, 230))
S.save(out, quality=90); print('TILE', out, S.size)
