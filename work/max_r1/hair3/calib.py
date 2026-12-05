# calib.py FIELDS.npz RENDERDIR OUT.npz [PREV.npz] [gain] : silhouette calibration of the hull radius from a render.
# For every hair direction that a view sees edge-on, the signed gap between the drawing's and the render's (smoothed) outlines at the
# projected envelope point -> radial correction (m); views averaged with edge-on weights (least squares compromise where drawings disagree).
import sys, cv2, numpy as np; sys.path.insert(0,'/home/jade/Documents/vibesong/work/max_r1/hair3'); from lib import *
sys.path.insert(0,W+'/metric'); from refprep import masks
F=np.load(sys.argv[1]); RD=sys.argv[2]; OUT=sys.argv[3]; prev=np.load(sys.argv[4])['corr'] if len(sys.argv)>4 and sys.argv[4]!='none' else 0
gain=float(sys.argv[5]) if len(sys.argv)>5 else 0.8
C=np.array([0,-0.015,1.50]); D=F['D']; R=F['Rout']; H=F['hcov']>0.3
VS=['head_front','head_q34_l','head_q34_r','head_profile_l','head_profile_r','head_q34_high','head_q34_low','head_back']
def sdf(m):
    m=cv2.GaussianBlur(m.astype(np.float32),(0,0),4)>0.5
    a=cv2.distanceTransform((~m).astype(np.uint8),cv2.DIST_L2,5); b=cv2.distanceTransform(m.astype(np.uint8),cv2.DIST_L2,5)
    return a-b   # + outside
num=np.zeros(D.shape[:2]); den=np.zeros(D.shape[:2])+1e-9
for v in VS:
    A=~masks(cv2.imread(f'{R2}/{v}.png'))['bg']; B=~masks(cv2.imread(f'{RD}/{v}.png'))['bg']
    sA=sdf(A); sB=sdf(B); c=cam(v); P=C+D*R[...,None]; q=proj(c,P)
    x=np.clip(q[...,0].round().astype(int),0,1023); y=np.clip(q[...,1].round().astype(int),0,1023)
    dc=D@camdir_b(c); w=np.exp(-(dc/0.25)**2)*H*(q[...,1]<690)
    w*=(np.abs(sB[y,x])<25)   # only where the envelope point is near the render outline
    corr=(sB[y,x]-sA[y,x])*c['S']/1024
    num+=w*np.clip(corr,-0.02,0.02); den+=w
    print(v,'mean |gap| mm %.2f'%(1000*(np.abs(corr)*w).sum()/w.sum()))
delta=num/den; cov=den>0.05
def blur(G,k):
    for _ in range(k): G=(np.roll(G,1,1)+np.roll(G,-1,1)+2*G)/4; G[1:-1]=(G[:-2]+G[2:]+2*G[1:-1])/4
    return G
dw=blur(delta*cov,8); cw=blur(cov.astype(float),8); delta=np.where(cw>0.05,dw/np.maximum(cw,1e-6),0)
corr=prev+gain*delta; np.savez_compressed(OUT,corr=corr); print('delta mm: mean %.2f  p5 %.2f p95 %.2f'%(1000*delta[H].mean(),1000*np.percentile(delta[H],5),1000*np.percentile(delta[H],95)))
