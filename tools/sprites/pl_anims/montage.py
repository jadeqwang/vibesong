"""Stack several animation direction folders into one labelled QA sheet (frames cropped to the union bbox, baseline line drawn).
usage: montage.py out.png scale dir1 dir2 ...   (dirs relative to assets/sprites/pixellab/)"""
import sys, glob, os
from PIL import Image, ImageDraw
out=sys.argv[1]; s=int(sys.argv[2]); dirs=sys.argv[3:]; root='assets/sprites/pixellab/'
rows=[]
for d in dirs:
    fr=[Image.open(p).convert('RGBA') for p in sorted(glob.glob(root+d+'/frame_*.png'))]
    if not fr: print('EMPTY',d); continue
    bb=None
    for f in fr:
        b=f.getbbox()
        if b: bb=b if bb is None else (min(bb[0],b[0]),min(bb[1],b[1]),max(bb[2],b[2]),max(bb[3],b[3]))
    rows.append((d,[f.crop(bb) for f in fr],bb,[f.getbbox() for f in fr]))
W=max(sum(f.width*s+6 for f in r[1]) for r in rows)+8; H=sum(r[1][0].height*s+18 for r in rows)
o=Image.new('RGBA',(max(W,420),H),(96,100,110,255)); dr=ImageDraw.Draw(o); y=0
for d,fr,bb,bbs in rows:
    dr.text((4,y+2),f'{d}  bbox={bb} bottoms={[b[3] for b in bbs]}',fill=(255,255,255,255)); x=4
    for f in fr:
        o.alpha_composite(f.resize((f.width*s,f.height*s),Image.NEAREST),(x,y+16)); x+=f.width*s+6
    y+=fr[0].height*s+18
o.save(out); print(out,o.size)
