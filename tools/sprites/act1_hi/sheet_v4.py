"""contact sheet of candidate pngs: sheet_v4.py out.png scale cols files... (0 gens)"""
import sys
from PIL import Image, ImageDraw
out, sc, cols = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); fs = sys.argv[4:]
ims = [Image.open(f).convert('RGBA') for f in fs]; w = max(i.width for i in ims) * sc; h = max(i.height for i in ims) * sc
rows = (len(ims) + cols - 1) // cols; S = Image.new('RGBA', (cols * (w + 4), rows * (h + 14)), (239, 230, 210, 255)); d = ImageDraw.Draw(S)
for k, im in enumerate(ims):
    x, y = (k % cols) * (w + 4), (k // cols) * (h + 14); S.alpha_composite(im.resize((im.width * sc, im.height * sc), Image.NEAREST), (x, y + 12)); d.text((x + 2, y), str(k), fill=(200, 0, 0, 255))
S.save(out)
