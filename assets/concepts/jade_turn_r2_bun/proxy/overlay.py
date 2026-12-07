"""overlay.py IMG_DIR OUT.jpg VIEW...: guide (head grey made transparent) over each image; bun outline red."""
import sys, numpy as np, os
from PIL import Image
from scipy import ndimage
HERE = os.path.dirname(os.path.abspath(__file__))
d, out, views = sys.argv[1], sys.argv[2], sys.argv[3:]
tiles = []
for v in views:
    g = np.asarray(Image.open(f"{HERE}/guides/{v}_guide.png").convert("RGB")).astype(int)
    im = np.asarray(Image.open(f"{d}/{v}.png").convert("RGB")).astype(int)
    bun = (abs(g - 45).max(2) < 12); pen = (g.max(2) - g.min(2)) > 60
    head = abs(g - 150).max(2) < 10
    o = im.copy()
    he = head & ~ndimage.binary_erosion(head, iterations=2); o[he] = (0, 220, 0)
    be = bun & ~ndimage.binary_erosion(bun, iterations=2); o[be] = (255, 0, 0)
    o[pen] = (o[pen] * 0.35 + g[pen] * 0.65)
    tiles.append(Image.fromarray(o.astype(np.uint8)))
W = Image.new("RGB", (1024 * len(tiles), 1280)); [W.paste(t, (i * 1024, 0)) for i, t in enumerate(tiles)]
W.resize((512 * len(tiles), 640)).save(out, quality=90)
