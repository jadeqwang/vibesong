"""sheet.py OUT TAKE_SPEC... (VIEW_TAKE): per view: composited take | overlay with the guide's pencils (outline) + bun ellipse."""
import sys, numpy as np
from PIL import Image
from scipy import ndimage
R = "/home/jade/Documents/vibesong"; G = R + "/assets/concepts/jade_turn_r2_bun/proxy/guides"
tiles = []
for spec in sys.argv[2:]:
    v, t = spec.rsplit("_", 1)
    im = np.asarray(Image.open(f"{R}/work/jade_bun/v3/al/{v}_{t}.png").convert("RGB")).copy()
    g = np.asarray(Image.open(f"{G}/{v}_guide.png").convert("RGB")).astype(int)
    pen = (g.max(2) - g.min(2)) > 60; bun = abs(g - 45).max(2) < 14
    o = im.copy()
    pe = pen & ~ndimage.binary_erosion(pen, iterations=2); o[pe] = (0, 255, 255)
    be = bun & ~ndimage.binary_erosion(bun, iterations=2); o[be] = (255, 0, 0)
    crop = lambda a: Image.fromarray(a).crop((0, 80, 1024, 900)).resize((410, 328))
    tiles += [crop(im), crop(o)]
W = Image.new("RGB", (820 * 2, 328 * ((len(tiles) + 3) // 4)), "white")
for i, t in enumerate(tiles): W.paste(t, ((i % 4) * 410, (i // 4) * 328))
W.save(sys.argv[1], quality=90)
