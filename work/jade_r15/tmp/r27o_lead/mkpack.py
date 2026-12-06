"""mkpack.py SEED OUTDIR cand_prefix base_prefix view1,view2,... : eye pack, each view in both orders, shuffled; key json next to OUTDIR"""
import sys, json, random
from pathlib import Path
from PIL import Image, ImageDraw
seed, out, cp, bp, views = sys.argv[1:6]; seed = int(seed); out = Path(out); out.mkdir(parents=True, exist_ok=True)
D = Path('/home/jade/Documents/vibesong/work/jade_r15/tmp/r27o_lead/full')
items = [(v, s) for v in views.split(',') for s in 'AB']; random.Random(seed).shuffle(items)
key = {}
for i, (v, cs) in enumerate(items):
    c = Image.open(D / f'{cp}_{v}.png').convert('RGB'); b = Image.open(D / f'{bp}_{v}.png').convert('RGB')
    A, B = (c, b) if cs == 'A' else (b, c)
    G = Image.new('RGB', (A.width, A.height * 2 + 40), (40, 40, 40)); G.paste(A, (0, 20)); G.paste(B, (0, A.height + 40))
    d = ImageDraw.Draw(G); d.text((5, 3), 'A (top)', fill=(255, 255, 0)); d.text((5, A.height + 23), 'B (bottom)', fill=(255, 255, 0))
    G.save(out / f'pair_{i:02d}.png'); key[f'pair_{i:02d}'] = dict(view=v, candidate_side=cs)
json.dump(key, open(str(out) + '_KEY.json', 'w'), indent=1); print(len(key))
