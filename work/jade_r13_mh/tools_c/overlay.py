"""overlay.py RENDER_FRONT.png LM.json OUT_PREFIX : align the ortho front render (ortho 0.34 m over the image, target z 1.465) to the concept crop
(b/ref_crop.png, 1000 px; eyes at (360,478) and (655,478)) on the eye line + inter-eye distance; writes _ov.jpg (50% blend), _edge.jpg (render edges in red over ref), _sbs.jpg."""
import sys, json, numpy as np
from PIL import Image, ImageFilter, ImageDraw
R = '/home/jade/Documents/vibesong/work/jade_r13_mh'
import os; ref = Image.open(f"{R}/b/{os.environ.get('REF', 'ref_crop.png')}").convert('RGB'); im = Image.open(sys.argv[1]).convert('RGB'); lm = json.load(open(sys.argv[2])); out = sys.argv[3]
W = im.size[0]; ppm = W / 0.34; ex = lm['eye_x'] * ppm; ey = W / 2 - (lm['eye_z'] - 1.465) * ppm
s = 295.0 / (2 * ex); cx, cy = 507.5, 478.0
# affine: ref(x,y) -> render: xr = W/2 + (x-cx)/s ; yr = ey + (y-cy)/s
al = im.transform((1000, 1000), Image.AFFINE, (1 / s, 0, W / 2 - cx / s, 0, 1 / s, ey - cy / s), Image.BICUBIC, fillcolor=(201, 205, 214))
Image.blend(ref, al, 0.5).save(out + '_ov.jpg', quality=90)
e = np.asarray(al.convert('L').filter(ImageFilter.FIND_EDGES)).astype(float); a = np.asarray(ref).astype(float).copy(); m = (e > 28)[..., None]
a = np.where(m, np.array([255, 0, 0.0]), a); ed = Image.fromarray(a.astype('uint8'))
d = ImageDraw.Draw(ed)
for i in range(1, 10): d.line([(i * 100, 0), (i * 100, 1000)], fill=(0, 255, 255), width=1); d.line([(0, i * 100), (1000, i * 100)], fill=(0, 255, 255), width=1)
ed.save(out + '_edge.jpg', quality=90)
sb = Image.new('RGB', (3000, 1000)); sb.paste(ref, (0, 0)); sb.paste(al, (1000, 0)); sb.paste(ed, (2000, 0)); sb.resize((1800, 600), Image.LANCZOS).save(out + '_sbs.jpg', quality=90)
