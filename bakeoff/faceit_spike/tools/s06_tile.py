"""s06_tile.py DIR OUT.jpg COLS: tile labelled pngs"""
import sys, glob, os
from PIL import Image, ImageDraw
d, out, cols = sys.argv[1], sys.argv[2], int(sys.argv[3])
fs = sorted(glob.glob(d + '/*.png')); W = 300
ims = [Image.open(f).convert('RGB').resize((W, W)) for f in fs]
rows = (len(ims) + cols - 1) // cols; sheet = Image.new('RGB', (cols * W, rows * (W + 22)), 'white'); dr = ImageDraw.Draw(sheet)
for i, (f, im) in enumerate(zip(fs, ims)):
    x, y = (i % cols) * W, (i // cols) * (W + 22); sheet.paste(im, (x, y + 22)); dr.text((x + 4, y + 5), os.path.basename(f)[3:-4], fill='black')
sheet.save(out, quality=88); print(out, sheet.size)
