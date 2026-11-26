"""Style reference composites for PixelLab from_style calls (Act I graphite-on-paper), built from the APPROVED art
(tiles_trial/props_paper + candM_mix). 0 gens. Usage: .venv/bin/python -I tools/sprites/act1_hi/style.py"""
import os
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
TT = os.path.join(ROOT, 'assets/sprites/pixellab/tiles_trial')
OUT = os.path.join(ROOT, 'assets/sprites/pixellab/act1_hi/_work/style')
P = lambda n: Image.open(os.path.join(TT, 'props_paper', n + '.png')).convert('RGBA')
M = lambda n: Image.open(os.path.join(TT, 'candM_mix', n + '.png')).convert('RGBA')

def bbox_crop(im): return im.crop(im.getbbox())
def paste_b(cv, im, cx, by):
    im = bbox_crop(im); cv.alpha_composite(im, (cx - im.width // 2, by - im.height))

# 128: a two-arch arcade with a brick course on top, standing on cap tiles, cypress beside (a big structure drawn at prop scale)
cv = Image.new('RGBA', (128, 128), (0, 0, 0, 0))
arch = bbox_crop(P('arch'))
for i in range(4): cv.alpha_composite(M('cap%d' % (i % 3)), (i * 32, 96))
x = 4
for i in range(2): cv.alpha_composite(arch, (x, 96 - arch.height)); x += arch.width - 6
paste_b(cv, P('cypress'), 112, 96)
cv.save(os.path.join(OUT, 'st128_arcade.png'))
# 128: ruined wall + column + tree
cv = Image.new('RGBA', (128, 128), (0, 0, 0, 0))
paste_b(cv, P('ruined_wall'), 40, 124); paste_b(cv, P('column'), 100, 124); paste_b(cv, P('tree'), 64, 66); paste_b(cv, P('boulder'), 20, 64); paste_b(cv, P('bush'), 108, 62)
cv.save(os.path.join(OUT, 'st128_ruins.png'))
# 256: a scene of ruins at prop scale (one style image above 170 px)
cv = Image.new('RGBA', (256, 256), (0, 0, 0, 0))
for i in range(8): cv.alpha_composite(M('cap%d' % (i % 3)), (i * 32, 224))
x = 6
for i in range(3): cv.alpha_composite(arch, (x, 224 - arch.height)); x += arch.width - 6
paste_b(cv, P('column'), 196, 224); paste_b(cv, P('cypress'), 236, 224)
paste_b(cv, P('ruined_wall'), 60, 150); paste_b(cv, P('tree'), 150, 150); paste_b(cv, P('well'), 215, 150); paste_b(cv, P('boulder'), 110, 150)
paste_b(cv, P('bush'), 40, 76); paste_b(cv, P('fence'), 110, 76); paste_b(cv, P('signpost'), 170, 76); paste_b(cv, P('lamp'), 225, 80)
cv.save(os.path.join(OUT, 'st256_scene.png'))
# 32 / 64 singles for small props
for n in ['bush', 'crate', 'well', 'signpost', 'boulder', 'pencil', 'flag', 'books']:
    P(n).save(os.path.join(OUT, 'st64_%s.png' % n))
print('ok', os.listdir(OUT))
