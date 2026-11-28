"""fret_hold before/after contact sheet: rows = (hero, view), columns = before | after per time, labelled.
usage: fret_sheet.py out.jpg <before_dir> <after_dir> --heroes max,charlie --views face,player,below,top --times 83.0,84.4
       [--pat 'fret_{hero}_{view}_0.42_{t}.png'] [--w 480] [--labels before,after]"""
import sys, os, argparse
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('before'); ap.add_argument('after')
ap.add_argument('--heroes', default='max,charlie'); ap.add_argument('--views', default='face,player,below,top'); ap.add_argument('--times', default='83.0,84.4')
ap.add_argument('--pat', default='fret_{hero}_{view}_0.42_{t}.png'); ap.add_argument('--w', type=int, default=480); ap.add_argument('--labels', default='before,after')
a = ap.parse_args()
lb = a.labels.split(','); ts = a.times.split(','); W = a.w; Hh = int(W * 9 / 16)
rows = [(h, v) for h in a.heroes.split(',') for v in a.views.split(',')]
cols = [(t, k) for t in ts for k in (0, 1)]
S = Image.new('RGB', (W * len(cols), Hh * len(rows)), (40, 40, 40)); d = ImageDraw.Draw(S)
for r, (h, v) in enumerate(rows):
    for c, (t, k) in enumerate(cols):
        p = os.path.join([a.before, a.after][k], a.pat.format(hero=h, view=v, t=t))
        if os.path.exists(p):
            im = Image.open(p).convert('RGB').resize((W, Hh)); S.paste(im, (c * W, r * Hh))
        d.rectangle([c * W, r * Hh, c * W + 230, r * Hh + 18], fill=(0, 0, 0)); d.text((c * W + 4, r * Hh + 3), f'{h} {v} {t}s  {lb[k]}', fill=(255, 255, 0) if k else (200, 200, 200))
S.save(a.out, quality=88); print('sheet', a.out, S.size)
