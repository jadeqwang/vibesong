"""tiled_view.py <out.png> <scale> <files...>: each tile repeated 3x horizontally, one row per tile (seam check)."""
import sys
from PIL import Image
out, scale = sys.argv[1], int(sys.argv[2])
ims = [Image.open(f).convert('RGBA') for f in sys.argv[3:]]
w, h = ims[0].size
cols = 3  # groups per row
rows = (len(ims) + cols - 1) // cols
s = Image.new('RGBA', (cols * (3 * w + 4), rows * (h + 4)), (255, 0, 255, 255))
for k, im in enumerate(ims):
    for r in range(3):
        s.paste(im, ((k % cols) * (3 * w + 4) + r * w, (k // cols) * (h + 4)))
s.resize((s.width * scale, s.height * scale), Image.NEAREST).save(out)
