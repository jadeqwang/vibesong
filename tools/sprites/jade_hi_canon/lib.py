"""shared pixel-edit helpers for the Jade v3 hi canon fixes (2026-11-23)"""
from PIL import Image
import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from px import cls, rgb, load, dump
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..'))
ORIG=ROOT+'/assets/sprites/pixellab/jade_v3_hi/Idle/rotations/'
WORK=ROOT+'/assets/sprites/pixellab/jade_v3_hi_canon/_work/'
T=(0,0,0,0)
C=dict(
 K=rgb('#000000'), W=rgb('#e2f0f1'), w=rgb('#c9dce9'), l=rgb('#acc4d8'), g=rgb('#96adc7'), d=rgb('#849ebb'), D=rgb('#687d9b'), e=rgb('#516279'),
 O=rgb('#f47412'), H=rgb('#fd9e27'), o=rgb('#df560a'), r=rgb('#cb470d'), R=rgb('#a63a16'),
 n=rgb('#293255'), N=rgb('#181a39'), m=rgb('#1e2648'),
 k=rgb('#3b4147'), j=rgb('#25282f'), i=rgb('#1c1f24'), h=rgb('#121314'),
 B=rgb('#8bbce6'), b=rgb('#6f9fd0'),
 Y=rgb('#ffd83a'), y=rgb('#e2a51c'), Z=rgb('#fff0a0'),
 P=rgb('#f18390'), p=rgb('#c85f78'),
 U=rgb('#5b9df2'), u=rgb('#2f6cc8'),
 s=rgb('#fbc09e'), S=rgb('#f19075'),
)
C['.']=T; C['#']=C['K']
def art(im, x0, y0, rows, mirror_axis2=None, legend=C, skip=' _', flip=False):
    """paint ASCII art at x0,y0; chars in skip leave the pixel alone.
    mirror_axis2 (=2*axis): also paint the mirrored copy x'=axis2-x. flip: paint rows reversed left-right."""
    px=im.load()
    for j,row in enumerate(rows):
        if flip: row=row[::-1]
        for i,ch in enumerate(row):
            if ch in skip: continue
            px[x0+i,y0+j]=legend[ch]
            if mirror_axis2 is not None: px[mirror_axis2-(x0+i),y0+j]=legend[ch]
def recolor(im, box, mapping, cond=None):
    """mapping: class char -> colour or callable(x,y,p); box inclusive"""
    px=im.load(); x0,y0,x1,y1=box
    for y in range(y0,y1+1):
        for x in range(x0,x1+1):
            p=px[x,y]; c=cls(p)
            if c in mapping and (cond is None or cond(x,y)):
                v=mapping[c]; px[x,y]=v(x,y,p) if callable(v) else v
def rib(im, box, classes='OorsP?Ww', phase=0, cond=None):
    """white vertical ribbing"""
    def f(x,y,p): return C['W'] if (x+phase)%2==0 else C['l']
    recolor(im, box, {c:f for c in classes}, cond)
def white_from_orange(x,y,p):
    c=cls(p)
    return {'O':C['W'],'o':C['w'],'r':C['g'],'s':C['w'],'?':C['g'],'P':C['w'],'Y':C['W']}.get(c,p)
WFO={c:white_from_orange for c in 'Oor?'}
def circle(im, cx, cy, d, col, only=None):
    px=im.load(); r=d/2
    for y in range(int(cy-r)-1,int(cy+r)+2):
        for x in range(int(cx-r)-1,int(cx+r)+2):
            if (x+0.5-cx)**2+(y+0.5-cy)**2<=r*r+0.01:
                if only is None or cls(px[x,y]) in only: px[x,y]=col
def pencil(im, cap, base, capcol, mode='behind', hw=2.4, capL=4.0, ferL=3.0, light=(-1,-1), outline=True, protect=None):
    """draw a pencil from cap end (x,y) to base (x,y). mode 'behind': only on transparent pixels; 'front': over everything.
    capcol 'P' pink / 'U' blue. protect: set of (x,y) never touched."""
    px=im.load(); W,H=im.size
    cx,cy=cap; bx,by=base; L=math.hypot(bx-cx,by-cy); ux,uy=(bx-cx)/L,(by-cy)/L; nx,ny=-uy,ux
    if nx*light[0]+ny*light[1]>0: nx,ny=-nx,-ny   # n points to the shadow side
    lo={'P':'p','U':'u'}[capcol]
    drawn=set()
    for y in range(max(0,int(min(cy,by)-hw-2)),min(H,int(max(cy,by)+hw+3))):
        for x in range(max(0,int(min(cx,bx)-hw-2)),min(W,int(max(cx,bx)+hw+3))):
            vx,vy=x+0.5-cx,y+0.5-cy; t=vx*ux+vy*uy; dd=vx*nx+vy*ny
            if t<-0.2 or t>L: continue
            lim=hw if t>=1.2 else hw-1.0
            if abs(dd)>lim: continue
            if protect and (x,y) in protect: continue
            if mode=='behind' and px[x,y][3]!=0: continue
            if t<capL: col=C[capcol] if dd<hw*0.35 else C[lo]
            elif t<capL+ferL:
                col=C['W'] if dd<-hw*0.3 else (C['g'] if dd<hw*0.35 else C['D'])
                if abs(t-(capL+ferL/2))<0.5: col=C['d'] if dd<hw*0.35 else C['e']
            else: col=C['Z'] if dd<-hw*0.55 else (C['Y'] if dd<hw*0.35 else C['y'])
            px[x,y]=col; drawn.add((x,y))
    if outline:
        for (x,y) in list(drawn):
            for ax,ay in ((1,0),(-1,0),(0,1),(0,-1)):
                X,Y=x+ax,y+ay
                if 0<=X<W and 0<=Y<H and (X,Y) not in drawn:
                    if px[X,Y][3]==0: px[X,Y]=C['K']
                    elif mode=='front' and not (protect and (X,Y) in protect): px[X,Y]=C['K']
    return drawn
def diff_count(a,b):
    pa,pb=a.load(),b.load()
    return sum(1 for y in range(a.size[1]) for x in range(a.size[0]) if pa[x,y]!=pb[x,y])
