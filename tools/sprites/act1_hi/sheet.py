"""contact sheet of a folder of PNGs on paper: sheet.py <dir> <out.png> [cols] [scale]"""
import sys, os, glob
from PIL import Image
d, out = sys.argv[1], sys.argv[2]; cols = int(sys.argv[3]) if len(sys.argv) > 3 else 4; k = int(sys.argv[4]) if len(sys.argv) > 4 else 2
fs = sorted(glob.glob(os.path.join(d, '*.png')), key=lambda f: (len(os.path.basename(f)), f))
ims = [Image.open(f).convert('RGBA') for f in fs]
w = max(i.width for i in ims); h = max(i.height for i in ims); rows = (len(ims) + cols - 1) // cols
sh = Image.new('RGBA', (cols * (w + 4), rows * (h + 4)), (239, 230, 210, 255))
for n, im in enumerate(ims): sh.alpha_composite(im, ((n % cols) * (w + 4) + 2, (n // cols) * (h + 4) + 2))
sh.resize((sh.width * k, sh.height * k), Image.NEAREST).save(out); print(out, sh.size, len(ims))
