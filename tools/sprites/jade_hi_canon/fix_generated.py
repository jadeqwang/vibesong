"""Build the final 8 rotations of "Jade v3 hi canon".
south/north = exact pixel fixes of the jade_v3_hi originals (edit_south.py / edit_north.py);
the other six = PixelLab v3 rotations generated from those two (take a, 4df8e3bb-...), then pixel-fixed here:
pencils redrawn from one 3D model (pencils.py), RARE EARTH tidied in NE/NW, far headphone cup recoloured in W, chest dot rounded in SE.
usage: fix_generated.py <gen_dir> <south_fix.png> <north_fix.png> <out_dir>"""
import sys, os, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import pencils
gen,sfix,nfix,out=sys.argv[1:5]
os.makedirs(out,exist_ok=True)
shutil.copy(sfix,out+'/south.png'); shutil.copy(nfix,out+'/north.png')
MINI={'R':["XX","XX","XX","X.","X."],'A':[".X","XX","XX","XX","XX"],'E':["XX","X.","XX","X.","XX"],
      'T':["XX",".X",".X",".X",".X"],'H':["X.","XX","XX","XX","X."]}
def mini_text(px,x0,y0,col):
    """RARE EARTH as 2x5 letter-like marks (28 px wide): the back is foreshortened in the diagonal views, real letters do not fit"""
    x=x0
    for wi,word in enumerate(('RARE','EARTH')):
        for ch in word:
            for j,row in enumerate(MINI[ch]):
                for i,c in enumerate(row):
                    if c=='X': px[x+i,y0+j]=col
            x+=3
        x+=2
def is_dot_blue(p): return p[3] and p[0]<175 and p[2]>205 and p[2]-p[0]>55 and p[1]>150
def fix_ne(im):
    px=im.load()
    for y in range(93,100):
        for x in range(104,136):
            if cls(px[x,y]) not in 'W': px[x,y]=C['W']
    mini_text(px,105,94,C['n'])
def fix_nw(im):
    px=im.load()
    for y in range(93,100):
        for x in range(118,150):
            if cls(px[x,y]) not in 'W': px[x,y]=C['W']
    mini_text(px,121,94,C['n'])
def fix_w(im):
    px=im.load()
    # far (right-ear) cup showing in front of the neck was drawn dark red/brown: make it the same dark shell as the near cup
    for y in range(64,79):
        for x in range(99,108):
            p=px[x,y]
            if p[3] and p[0]>p[2]+12 and cls(p) not in 'OoHs' and not (p[0]>200):   # reddish-brown, not the orange rim / skin
                v=max(p[:3]); px[x,y]=C['r'] if v>100 else (C['R'] if v>60 else px[x,y])   # dim orange rim, like the far cup in the east view
def fix_se(im):
    px=im.load()
    # far-side chest dot: foreshortened round dot (4 wide x 6 tall)
    for y in range(80,88):
        for x in range(146,153):
            if is_dot_blue(px[x,y]): px[x,y]=C['W']
    for y,(a,b) in {81:(149,150),82:(148,151),83:(148,151),84:(148,151),85:(148,151),86:(149,150)}.items():
        for x in range(a,b+1): px[x,y]=C['B']
POST={'north-east':fix_ne,'north-west':fix_nw,'west':fix_w,'south-east':fix_se}
for name in pencils.CFG:
    im=load(f'{gen}/{name}.png')
    pencils.fix(im,name)
    if name in POST: POST[name](im)
    im.save(f'{out}/{name}.png')
print('wrote',out)
