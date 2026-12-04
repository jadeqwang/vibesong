# Paint Jade's face textures in the VRoid UV layouts -> work/jade_r12/face/tex/*.png (names = material suffixes)
import numpy as np, os
from PIL import Image, ImageDraw, ImageFilter, ImageChops
R='/home/jade/Documents/vibesong/work/jade_r12'; B=f'{R}/base/tex'; O=f'{R}/face/tex'; os.makedirs(O,exist_ok=True)
SS=2
def canvas(w,h,col=(0,0,0,0)): return Image.new('RGBA',(w*SS,h*SS),col)
def fin(im,w,h): return im.resize((w,h),Image.LANCZOS)
def soft_shape(size,draw_fn,blur):
    m=Image.new('L',size,0); draw_fn(ImageDraw.Draw(m)); return m.filter(ImageFilter.GaussianBlur(blur*SS)) if blur else m
def paint(im,mask,col,alpha=1.0):
    lay=Image.new('RGBA',im.size,col+(255,)); m=mask.point(lambda v:int(v*alpha)); im.paste(lay,(0,0),m) if im.mode=='RGB' else im.alpha_composite(Image.merge('RGBA',(*lay.split()[:3],m)))
def ell(d,cx,cy,rx,ry,fill=255): d.ellipse([(cx-rx)*SS,(cy-ry)*SS,(cx+rx)*SS,(cy+ry)*SS],fill=fill)

# ---------- iris (2048x1024; centres (512,496),(1536,496), radius 222) ----------
W,H=2048,1024
def iris_tile(r=258):
    n=r*2*SS; y,x=np.mgrid[0:n,0:n].astype('f'); c=n/2; dx=(x-c)/(r*SS); dy=(y-c)/(r*SS); d=np.hypot(dx,dy)
    top=np.array([12,8,8],'f'); mid=np.array([28,16,13],'f'); bot=np.array([66,38,24],'f')
    t=np.clip((dy+1)/2,0,1)[...,None]
    col=np.where(t<0.55, top+(mid-top)*(t/0.55), mid+(bot-mid)*((t-0.55)/0.45))
    # lighter lower crescent (reflected light)
    cres=np.exp(-((d-0.62)/0.16)**2)*np.clip(dy,0,1)[...]; col+=cres[...,None]*np.array([40,24,12],'f')
    # radial fibres, subtle
    ang=np.arctan2(dy,dx); fib=(np.sin(ang*46)+np.sin(ang*19+1.3))*0.5; col*= (1+0.05*fib*np.clip((d-0.4)/0.5,0,1))[...,None]
    # upper lid shadow
    sh=np.clip(( -dy-0.25)/0.6,0,1); col*= (1-0.45*sh)[...,None]
    # pupil
    pup=np.clip((0.46-d)/0.02,0,1); col=col*(1-pup[...,None])+np.array([12,8,8],'f')*pup[...,None]
    # limbal ring
    ring=np.clip((d-0.86)/0.10,0,1); col=col*(1-0.8*ring[...,None])+np.array([24,14,12],'f')*0.8*ring[...,None]
    a=np.clip((1.0-d)/0.012,0,1)
    return Image.fromarray(np.dstack([np.clip(col,0,255),a*255]).astype('u1'),'RGBA')
ir=canvas(W,H); t=iris_tile()
for cx in (512,1536): ir.alpha_composite(t,((cx-258)*SS,(496-258)*SS))
fin(ir,W,H).save(f'{O}/000_00_EyeIris_00_EYE.png')
# ---------- highlight ----------
hl=canvas(W,H)
for cx in (512,1536):
    m=soft_shape(hl.size,lambda d:(ell(d,cx-92,496-104,62,50),ell(d,cx+100,496+108,20,20)),1.2); paint(hl,m,(255,255,255))
fin(hl,W,H).save(f'{O}/000_00_EyeHighlight_00_EYE.png')
# ---------- brows (2048x512). cards: x 100-925 and 1125-1950; inner ends near the centre ----------
bw=canvas(2048,512)
BROW=(32,25,27)
def brow(d,x_in,x_out,y_in,y_mid,y_out,th_in,th_mid,th_out,sgn):
    # polygon along a quadratic centre-line with varying thickness
    pts_u=[];pts_l=[]
    for i in range(41):
        t=i/40; x=x_in+(x_out-x_in)*t
        y=(1-t)**2*y_in+2*(1-t)*t*y_mid+t*t*y_out
        th=(1-t)**2*th_in+2*(1-t)*t*th_mid+t*t*th_out
        pts_u.append((x*SS,(y-th/2)*SS)); pts_l.append((x*SS,(y+th/2)*SS))
    d.polygon(pts_u+pts_l[::-1],fill=255)
    d.ellipse([(x_in-th_in/2)*SS,(y_in-th_in/2)*SS,(x_in+th_in/2)*SS,(y_in+th_in/2)*SS],fill=255)
# image-left card (viewer's left): straighter. image-right card: slight arch.
mL=soft_shape(bw.size,lambda d:brow(d,880,470,384,366,384,86,80,22,-1),2.0)
mR=soft_shape(bw.size,lambda d:brow(d,1170,1580,384,346,388,86,80,22,1),2.0)
paint(bw,ImageChops.lighter(mL,mR),BROW,1.0)
fin(bw,2048,512).save(f'{O}/000_00_FaceBrow_00_FACE.png')
# ---------- eyeline: recolour the base one near-black, stronger alpha ----------
el=Image.open(f'{B}/000_00_FaceEyeline_00_FACE.png').convert('RGBA').resize((2048,512),Image.LANCZOS)
a=np.asarray(el).astype('f'); rgb=a[...,:3]; al=a[...,3]/255
lum=rgb.mean(-1); dark=(lum<150)[...,None]
rgb2=np.where(dark,np.array([26,19,21],'f'),rgb); al2=np.where(dark[...,0],np.clip(al*1.6,0,1),al*0.0)
al2=np.asarray(Image.fromarray((al2*255).astype('u1')).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(1.2))).astype('f')/255; rgb2=np.broadcast_to(np.array([26,19,21],'f'),rgb.shape)
Image.fromarray(np.dstack([rgb2,al2*255]).astype('u1'),'RGBA').save(f'{O}/000_00_FaceEyeline_00_FACE.png')
# ---------- skin (2048x2048 from 1024 base) ----------
sk=Image.open(f'{B}/000_00_Face_00_SKIN.png').convert('RGB').resize((2048,2048),Image.LANCZOS)
a=np.asarray(sk).astype('f'); a*=np.array([1.0,0.955,0.915]); sk=Image.fromarray(np.clip(a,0,255).astype('u1')).resize((2048*SS,2048*SS),Image.BILINEAR)
MX,MY=1023,1552      # mouth centre; corners at x=880 / 1172
# blush
m=soft_shape(sk.size,lambda d:(ell(d,520,1330,150,85),ell(d,1528,1330,150,85)),55); paint(sk,m,(240,140,130),0.30)
# lips
def upper(d):
    d.polygon([(x*SS,y*SS) for x,y in [(MX-112,MY+2),(MX-70,MY-20),(MX-26,MY-44),(MX,MY-35),(MX+26,MY-44),(MX+70,MY-20),(MX+112,MY+2),(MX+60,MY+6),(MX,MY+8),(MX-60,MY+6)]],fill=255)
def lower(d):
    d.polygon([(x*SS,y*SS) for x,y in [(MX-100,MY+2),(MX-50,MY+6),(MX,MY+8),(MX+50,MY+6),(MX+100,MY+2),(MX+74,MY+42),(MX+36,MY+64),(MX,MY+70),(MX-36,MY+64),(MX-74,MY+42)]],fill=255)
paint(sk,soft_shape(sk.size,upper,7),(214,124,118),0.32)
paint(sk,soft_shape(sk.size,lower,9),(226,138,130),0.40)
paint(sk,soft_shape(sk.size,lambda d:ell(d,MX,MY+36,36,11),7),(250,190,180),0.5)   # lower-lip light
paint(sk,soft_shape(sk.size,lambda d:d.line([((MX-132)*SS,(MY-11)*SS),((MX-100)*SS,(MY-1)*SS),((MX-55)*SS,(MY+6)*SS),(MX*SS,(MY+9)*SS),((MX+55)*SS,(MY+6)*SS),((MX+100)*SS,(MY-1)*SS),((MX+132)*SS,(MY-11)*SS)],fill=255,width=5*SS),1.5),(120,52,56),0.9)
# faint freckles across nose bridge and cheeks
import random; rnd=random.Random(7)
def freck(d):
    for i in range(46):
        x=rnd.gauss(NX0,210); y=1250+rnd.gauss(0,34)-abs(x-NX0)*0.04
        if abs(x-NX0)>420: continue
        r=rnd.uniform(3.0,5.5); ell(d,x,y,r,r)
NX0=1023
paint(sk,soft_shape(sk.size,freck,1.6),(200,136,112),0.22)
# nose: soft under-tip shadow + tiny side shade
NX,NY=1023,1356
paint(sk,soft_shape(sk.size,lambda d:ell(d,NX,NY+18,34,11),7),(200,120,108),0.72)
paint(sk,soft_shape(sk.size,lambda d:d.line([((NX+16)*SS,(NY-90)*SS),((NX+22)*SS,(NY-20)*SS)],fill=255,width=10*SS),9),(214,150,134),0.35)
paint(sk,soft_shape(sk.size,lambda d:(ell(d,NX-20,NY+12,6,4),ell(d,NX+20,NY+12,6,4)),2.5),(150,84,80),0.55)
paint(sk,soft_shape(sk.size,lambda d:ell(d,NX,NY-14,10,14),7),(255,236,226),0.5)
# double-eyelid crease
def crease(d):
    for cx in (700,1348):
        d.arc([(cx-150)*SS,(1108-98)*SS,(cx+150)*SS,(1108+98)*SS],205,335,fill=255,width=5*SS)
paint(sk,soft_shape(sk.size,crease,1.5),(176,104,92),0.75)
# nostril wings (soft)
paint(sk,soft_shape(sk.size,lambda d:(d.arc([(NX-40)*SS,(NY-12)*SS,(NX-8)*SS,(NY+26)*SS],100,230,fill=255,width=4*SS),d.arc([(NX+8)*SS,(NY-12)*SS,(NX+40)*SS,(NY+26)*SS],310,80,fill=255,width=4*SS)),2.5),(190,118,104),0.45)
# soft warm shade over the upper lids / socket
paint(sk,soft_shape(sk.size,lambda d:(ell(d,700,1040,150,40),ell(d,1348,1040,150,40)),28),(228,160,146),0.22)
sk.resize((2048,2048),Image.LANCZOS).save(f'{O}/000_00_Face_00_SKIN.png')
# ---------- mouth interior: dark cavity so open mouths read (base was pink-on-pink) ----------
mo=np.asarray(Image.open(f'{B}/000_00_FaceMouth_00_FACE.png').convert('RGB')).astype('f'); hh,ww=mo.shape[:2]
mo[hh//2:,:]=np.array([112,42,48],'f')*np.linspace(1.0,0.72,hh-hh//2)[:,None,None]          # cavity
tr=mo[:hh//2,ww//2:]; bg=(tr[...,0]>240)[...,None]; mo[:hh//2,ww//2:]=np.where(bg,np.array([150,60,64],'f'),tr*np.array([0.98,0.86,0.86]))   # tongue on darker floor
Image.fromarray(np.clip(mo,0,255).astype('u1')).save(f'{O}/000_00_FaceMouth_00_FACE.png')
pp=f'{R}/outfit/JadeBodySkin_patched.png'; b=Image.open(pp if os.path.exists(pp) else f'{B}/000_00_Body_00_SKIN.png').convert('RGBA'); a=np.asarray(b).astype('f'); a[...,:3]*=np.array([1.0,0.955,0.915]); Image.fromarray(np.clip(a,0,255).astype('u1'),'RGBA').save(f'{O}/000_00_Body_00_SKIN.png')
hp=f'{R}/hair/hair_tex.png'
if os.path.exists(hp):
    h=np.asarray(Image.open(hp).convert('RGB')).astype('f'); base=np.median(h.reshape(-1,3),axis=0); h2=base+(h-base)*np.where((h-base).sum(-1,keepdims=True)>0,0.5,1.0)
    Image.fromarray(np.clip(h2,0,255).astype('u1')).save(f'{O}/JadeHair.png')
print('painted')
