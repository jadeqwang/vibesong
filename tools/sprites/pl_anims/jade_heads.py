"""QA: zoomed heads of every Jade hair-up final strip frame (pencil caps check). usage: jade_heads.py out.png"""
import sys, glob
from PIL import Image
R='assets/sprites/pixellab/jade_v4/strips/'
fs=[f for n in ['jade_idle/east','jade_idle/west','jade_run/east','jade_run/west','jade_jump/east','jade_victory/east','jade_twin_draw/east'] for f in sorted(glob.glob(R+n+'/frame_*.png'))]
fs=[f for f in fs if not ('twin_draw' in f and f[-5] in '123')]
s=7; cells=[]
for f in fs:
    im=Image.open(f).convert('RGBA'); b=im.getbbox(); cells.append(im.crop((b[0],b[1],b[2],b[1]+26)))
n=(len(cells)+1)//2; W=max(sum(c.width*s+6 for c in cells[:n]),sum(c.width*s+6 for c in cells[n:]))+8
o=Image.new('RGBA',(W,2*(26*s+6)),(96,100,110,255)); x=4;y=3
for k,c in enumerate(cells):
    if k==n: x=4;y+=26*s+6
    o.alpha_composite(c.resize((c.width*s,c.height*s),Image.NEAREST),(x,y)); x+=c.width*s+6
o.save(sys.argv[1]); print(o.size,len(cells))
