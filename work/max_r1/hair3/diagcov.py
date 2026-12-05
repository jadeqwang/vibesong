# diagcov.py TAG : hcov field (and per-view hair votes) splatted at the scalp into the profile_l / q34_l / front cameras, with the drawing's hair outline
import sys, cv2, numpy as np; sys.path.insert(0,'/home/jade/Documents/vibesong/work/max_r1/hair3'); from lib import *
F=np.load(f'out/{sys.argv[1]}_fields.npz'); D=F['D']; rs=F['rs']; hc=F['hcov']; C=np.array([0,-0.015,1.50]); MK=np.load('out/refmask.npz')
P=C+D*rs[...,None]
def splat(v,val):
    c=cam(v); q=proj(c,P); im=cv2.imread(f'{R2}/{v}.png')//2; vis=(D@camdir_b(c))>0.05
    for (x,y,z),s,ok in zip(q.reshape(-1,3),val.reshape(-1),vis.reshape(-1)):
        if ok and 0<=x<1024 and 0<=y<1024: cv2.circle(im,(int(x),int(y)),2,(0,int(255*(1-s)),int(255*s)),-1)
    cs,_=cv2.findContours(MK[v+'_hair'].astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); cv2.drawContours(im,cs,-1,(255,255,0),2)
    return cv2.resize(im[60:760,100:924],(412,350))
rows=[]
VW=['head_profile_l','head_q34_l','head_front']
rows.append(np.hstack([splat(v,hc) for v in VW]))
for src in ['head_front','head_q34_l','head_profile_l']:   # what each drawing votes (hair matte at the scalp point through that camera)
    c=cam(src); q=proj(c,P+D*0.003); x=np.clip(q[...,0].round().astype(int),0,1023); y=np.clip(q[...,1].round().astype(int),0,1023); m=MK[src+'_hair'][y,x].astype(float)
    rows.append(np.hstack([splat(v,m) for v in VW]))
cv2.imwrite(f'out/{sys.argv[1]}_cov.jpg',np.vstack(rows))
