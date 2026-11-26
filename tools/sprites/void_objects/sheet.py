"""Contact sheet of every object in manifest.json on the void background (x3), with names. -> previews/void_objects_sheet.png"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
from common import *
F = ImageFont.truetype(os.path.join(ROOT, 'engine/assets/fonts/fusion-pixel-8px-proportional-zh_hans.ttf'), 8)
man = json.load(open(os.path.join(OUT, 'manifest.json')))['objects']
only = sys.argv[1:]  # optional name filter


def sheet(objs, path, W=640, scale=3):
    x, y, rowh, pos = 8, 8, 0, []
    ims = []
    for o in objs:
        im = Image.open(os.path.join(OUT, o.get('strip', o['file']))).convert('RGBA')
        if o.get('strip') and im.width > 200:   # long strips: show 4 frames
            im = im.crop((0, 0, o['size'][0] * 4, im.height))
        ims.append(im)
        cw = max(im.width, 8 + int(F.getlength(o['name'])))
        if x + cw + 8 > W: x = 8; y += rowh + 22; rowh = 0
        pos.append((x, y, cw)); x += cw + 12; rowh = max(rowh, im.height)
    H = y + rowh + 22
    sh = Image.new('RGBA', (W, H), VOID + (255,))
    d = ImageDraw.Draw(sh)
    for gx in range(0, W, 32): d.line((gx, 0, gx, H), fill=(26, 26, 31, 255))
    for gy in range(0, H, 32): d.line((0, gy, W, gy), fill=(26, 26, 31, 255))
    # row baseline alignment
    rows = {}
    for (px, py, cw), im in zip(pos, ims): rows[py] = max(rows.get(py, 0), im.height)
    for (px, py, cw), im, o in zip(pos, ims, objs):
        sh.alpha_composite(im, (px, py + rows[py] - im.height))
        d.text((px, py + rows[py] + 3), o['name'], font=F, fill=(120, 120, 128, 255))
    sh.convert('RGB').resize((W * scale, H * scale), Image.NEAREST).save(path)
    print(path, sh.size)


if __name__ == '__main__':
    for v in ('core', 'reserve', 'cut'):
        sheet([o for o in man if o['verdict'] == v], os.path.join(PREV, 'void_objects_sheet_%s.png' % v))
    sheet(sorted(man, key=lambda o: ('core', 'reserve', 'cut').index(o['verdict'])), os.path.join(PREV, 'void_objects_sheet_all.png'))
