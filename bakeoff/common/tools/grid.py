"""grid.py in.png out.png S R view : overlay metric grid (5cm lines, label 10cm). front: x=X ; side: x=-Y (cam at +X)."""
import sys
from PIL import Image, ImageDraw
im=Image.open(sys.argv[1]).convert('RGB'); S=float(sys.argv[3]); R=int(sys.argv[4]); zc=float(sys.argv[5])
d=ImageDraw.Draw(im); k=R/S
import math
for i in range(-60,61):
    v=i*0.05; px=R/2+v*k
    if 0<=px<R: d.line([(px,0),(px,R)],fill=(255,0,0) if i%2==0 else (255,170,170),width=1)
    if i%2==0 and 0<=px<R: d.text((px+2,2),f'{v:+.1f}',fill=(200,0,0))
for i in range(0,50):
    z=i*0.05; py=R/2-(z-zc)*k
    if 0<=py<R: d.line([(0,py),(R,py)],fill=(0,0,255) if i%2==0 else (170,170,255),width=1)
    if i%2==0 and 0<=py<R: d.text((2,py+1),f'{z:.1f}',fill=(0,0,200))
im.save(sys.argv[2])
