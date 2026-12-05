# diagear.py TAG view : splat at the scalp, zoomed on the ear/temple: green=HAIR final, red=vetoed by scalp veto, blue=within earcap(8mm) of ear, yellow=hcov>.5 but not HAIR; cyan = drawing hair outline
import sys, cv2, numpy as np; sys.path.insert(0,'/home/jade/Documents/vibesong/work/max_r1/hair3'); from lib import *
T,v=sys.argv[1],sys.argv[2]; F=np.load(f'out/{T}_fields.npz'); D=F['D']; rs=F['rs']; C=np.array([0,-0.015,1.50]); MK=np.load('out/refmask.npz')
P=C+D*rs[...,None]; c=cam(v); q=proj(c,P); im=cv2.imread(f'{R2}/{v}.png')//2+60; vis=(D@camdir_b(c))>0.1
H=F['HAIRF']; col=np.zeros(H.shape+(3,),int); col[F['hcov']>0.5]=(0,255,255); col[H]=(0,200,0); col[F['VETOS']&(F['hcov']>0.5)]=(0,0,255); col[F['EARD']<0.008]=(255,0,0)
for (x,y,z),cc,ok in zip(q.reshape(-1,3),col.reshape(-1,3),vis.reshape(-1)):
    if ok and 0<=x<1024 and 0<=y<1024 and cc.any(): cv2.circle(im,(int(x),int(y)),2,tuple(int(t) for t in cc),-1)
cs,_=cv2.findContours(MK[v+'_hair'].astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); cv2.drawContours(im,cs,-1,(255,255,0),1)
ren=cv2.imread(f'out/{T}_r/{v}.png')
cv2.imwrite(f'out/ear_{T}_{v}.jpg',np.hstack([im[150:650,250:800],ren[150:650,250:800]]))
