# draw plumb line (through hip-joint midpoint) + spine/neck/head chain on side_render.py outputs; optional label
import sys, json
from PIL import Image, ImageDraw
def draw(prefix, label=''):
    D = json.load(open(prefix + '_joints.json')); W, H = D['res']; ims = []
    for view in ('side', 'front'):
        im = Image.open(f'{prefix}_{view}.png').convert('RGB'); d = ImageDraw.Draw(im); P = D['proj'][view]
        px = lambda k: (P[k][0] * W, (1 - P[k][1]) * H)
        hm = ((px('LeftUpLeg')[0] + px('RightUpLeg')[0]) / 2, (px('LeftUpLeg')[1] + px('RightUpLeg')[1]) / 2)
        d.line([(hm[0], 0), (hm[0], H)], fill=(0, 140, 255), width=2)
        ch = ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head', 'HeadTop_End']
        d.line([px(k) for k in ch if k in P], fill=(255, 40, 40), width=3)
        for k in ch:
            if k in P: x, y = px(k); d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(255, 220, 0))
        if label: d.text((8, 8), f'{label} {view}', fill=(0, 0, 0))
        ims.append(im)
    out = Image.new('RGB', (W * 2, H), 'white'); out.paste(ims[0], (0, 0)); out.paste(ims[1], (W, 0)); out.save(prefix + '_ov.png'); return prefix + '_ov.png'
if __name__ == '__main__': print(draw(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else ''))
