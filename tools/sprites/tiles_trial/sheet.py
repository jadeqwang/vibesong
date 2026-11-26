"""Contact sheet: sheet.py <out.png> <scale> <cols> <files...>  (cells on paper, 2 px gap; index order = argv order)"""
import sys
from PIL import Image
out, scale, cols = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
ims = []
for f in sys.argv[4:]:
    try: ims.append(Image.open(f).convert('RGBA'))
    except Exception as e: print('skip', f, e)
w = max(i.width for i in ims) + 2; h = max(i.height for i in ims) + 2
rows = (len(ims) + cols - 1) // cols
s = Image.new('RGBA', (cols * w, rows * h), (255, 0, 255, 255))
for k, im in enumerate(ims):
    s.alpha_composite(im, ((k % cols) * w, (k // cols) * h))
s.resize((s.width * scale, s.height * scale), Image.NEAREST).save(out)
print(len(ims), ims[0].size)
