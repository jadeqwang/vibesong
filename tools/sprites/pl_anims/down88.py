"""Downscale the 256 px Jade v3 hi canon rotations to an 88 px canvas (figure 85 px tall, feet on y=86) by
block-mode sampling (most common colour per source block; keeps pixel-art edges crisp). usage: down88.py <src_dir> <out_dir>"""
import sys, os
from collections import Counter
from PIL import Image
src,out=sys.argv[1:3]; os.makedirs(out,exist_ok=True)
ref=Image.open(f'{src}/south.png').convert('RGBA'); bb=ref.getbbox()
H=85; sc=H/(bb[3]-bb[1])
for d in ['south','south-east','east','north-east','north','north-west','west','south-west']:
    im=Image.open(f'{src}/{d}.png').convert('RGBA'); px=im.load(); b=im.getbbox()
    cx=128  # canvas centre stays the centre
    o=Image.new('RGBA',(88,88),(0,0,0,0)); op=o.load()
    for y in range(88):
        for x in range(88):
            # target (x,y) -> source block
            sx0=cx+(x-44)/sc; sx1=cx+(x+1-44)/sc; sy0=bb[3]+(y-87)/sc; sy1=bb[3]+(y+1-87)/sc
            c=Counter()
            for yy in range(int(round(sy0)),max(int(round(sy1)),int(round(sy0))+1)):
                for xx in range(int(round(sx0)),max(int(round(sx1)),int(round(sx0))+1)):
                    if 0<=xx<256 and 0<=yy<256:
                        p=px[xx,yy]; c[p if p[3]>127 else None]+=1
            if not c: continue
            # centre-weighted: add the centre pixel twice
            xc=int((sx0+sx1)/2); yc=int((sy0+sy1)/2)
            if 0<=xc<256 and 0<=yc<256:
                p=px[xc,yc]; c[p if p[3]>127 else None]+=1.5
            m=c.most_common(1)[0][0]
            if m: op[x,y]=m
    o.save(f'{out}/{d}.png'); print(d,o.getbbox())
