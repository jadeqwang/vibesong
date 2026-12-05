# diagh.py FIELDS.npz OUT.jpg : outline of the hull-envelope over hair cells (and the scalp) projected into each view, on the drawing (green = envelope, red = drawing hair matte edge)
import sys, cv2, numpy as np; sys.path.insert(0,'/home/jade/Documents/vibesong/work/max_r1/hair3'); from lib import *
F=np.load(sys.argv[1]); C=np.array([0,-0.015,1.50]); D=F['D']; MK=np.load(HD+'/out/refmask.npz')
H=F['hcov']>0.5; R=np.where(H,F['Rout'],F['rs'])
P=(C+D*R[...,None]).reshape(-1,3); tiles=[]
for v in VALL:
    im=cv2.imread(f'{R2}/{v}.png'); p=proj(cam(v),P); x=np.clip(p[:,0].astype(int),0,1023); y=np.clip(p[:,1].astype(int),0,1023)
    M=np.zeros((1024,1024),np.uint8); M[y,x]=1; M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
    S=MK[v+'_sil'].astype(np.uint8); M[700:]=0; S[700:]=0
    iou=(M.astype(bool)&S.astype(bool)).sum()/(M.astype(bool)|S.astype(bool)).sum()
    cs,_=cv2.findContours(M,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); cv2.drawContours(im,cs,-1,(0,200,0),2)
    cv2.putText(im,f'{iou:.3f}',(20,60),0,1.5,(0,0,255),3); tiles.append(cv2.resize(im[:760],(300,222)))
    print(v,round(iou,4))
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(tiles[:5]),np.hstack(tiles[5:]+[tiles[0]*0])]))
