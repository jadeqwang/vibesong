# side-view sheet: crop each side_render.py output around the hip midpoint, draw the plumb line + spine chain, label, tile.
#   python sheet.py out.png prefix:label [prefix:label ...]
import sys, json
from PIL import Image, ImageDraw
def crop(prefix, label, view='side', w=260):
    D = json.load(open(prefix + '_joints.json')); W, H = D['res']; P = D['proj'][view]
    im = Image.open(f'{prefix}_{view}.png').convert('RGB'); d = ImageDraw.Draw(im)
    px = lambda k: (P[k][0] * W, (1 - P[k][1]) * H)
    hx = (px('LeftUpLeg')[0] + px('RightUpLeg')[0]) / 2
    d.line([(hx, 0), (hx, H)], fill=(0, 140, 255), width=2)
    d.line([px(k) for k in ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head', 'HeadTop_End'] if k in P], fill=(255, 40, 40), width=2)
    im = im.crop((int(hx - w / 2), 60, int(hx + w / 2), H - 60)); d = ImageDraw.Draw(im); d.rectangle([0, 0, w, 16], fill=(255, 255, 255)); d.text((4, 2), label, fill=(0, 0, 0)); return im
if __name__ == '__main__':
    ims = [crop(*a.split(':', 1)) for a in sys.argv[2:]]
    out = Image.new('RGB', (sum(i.width for i in ims), max(i.height for i in ims)), 'white'); x = 0
    for i in ims: out.paste(i, (x, 0)); x += i.width
    out.save(sys.argv[1]); print(sys.argv[1])
