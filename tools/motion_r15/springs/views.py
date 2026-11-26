import sys, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0,'.'); from dec import load
h=sys.argv[1]; part=sys.argv[2] if len(sys.argv)>2 else 'head'
m,p,occ,ex,col=load(h,part)
lab=None
if len(sys.argv)>3: lab=np.load(sys.argv[3])
def proj(axis, flip):
    o=np.moveaxis(occ,axis,0); c=np.moveaxis(col,axis,0)
    if lab is not None:
        L=np.moveaxis(lab,axis,0)
    if flip: o=o[::-1]; c=c[::-1]; L=L[::-1] if lab is not None else None
    hit=o.argmax(0); any_=o.any(0)
    I=np.take_along_axis(c,hit[None,...,None],0)[0].copy()
    if lab is not None:
        l=np.take_along_axis(L,hit[None],0)[0]
        pal=np.array([[0,0,0],[255,0,0],[0,255,0],[0,128,255],[255,255,0],[255,0,255],[0,255,255]])
        msk=l>0; I[msk]=(0.5*I[msk]+0.5*pal[l[msk]]).astype(np.uint8)
    I[~any_]=40
    return I
S=4; ims=[]
for ax,fl,name,hx,vy in [(0,True,'front(from +x) cols=z',2,1),(2,True,'side(from +z) cols=x',0,1),(2,False,'side(from -z)',0,1),(1,True,'top(from +y) rows=x cols=z',2,0)]:
    I=proj(ax,fl)  # remaining axes in order
    rem=[a for a in range(3) if a!=ax]
    # I indexes (rem[0],rem[1]); want rows=vy axis, cols=hx axis
    if rem.index(vy)==1: I=I.transpose(1,0,2)
    if vy==1: I=I[::-1]
    im=Image.fromarray(np.ascontiguousarray(I)).resize((I.shape[1]*S,I.shape[0]*S),Image.NEAREST)
    d=ImageDraw.Draw(im)
    for k in range(0,I.shape[1],10): d.line([(k*S,0),(k*S,4)],fill=(255,255,255)); d.text((k*S+1,5),str(k),fill=(200,200,200))
    for k in range(0,I.shape[0],10):
        kk = I.shape[0]-k if vy==1 else k
        d.line([(0,k*S),(4,k*S)],fill=(255,255,255)); d.text((5,k*S),str(kk),fill=(200,200,200))
    d.text((5,im.height-12),name,fill=(255,255,0))
    ims.append(im)
W=sum(i.width for i in ims)+10*len(ims); H=max(i.height for i in ims)
out=Image.new('RGB',(W,H),(0,0,0)); x=0
for i in ims: out.paste(i,(x,0)); x+=i.width+10
out.save(f'v_{h}_{part}{"_lab" if lab is not None else ""}.png'); print(occ.shape, p['origin'], 'neck idx', [-o/m['s'] for o in p['origin']])
