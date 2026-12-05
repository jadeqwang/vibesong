# fitback.py FIELDS.npz : fit the derived back camera (target shift, ortho scale) to the back drawing's silhouette using the hull of the other views -> out/backcam.json
import sys, cv2, numpy as np; sys.path.insert(0,'/home/jade/Documents/vibesong/work/max_r1/hair2'); from lib import *
F=np.load(sys.argv[1]); C=np.array([0,-0.015,1.50]); D=F['D']; rh=F['rh']; hc=F['hcov']
P=(C+D*rh[...,None]).reshape(-1,3); P=P[(P[:,2]>1.40)]
B=np.load(HD+'/out/refmask.npz')['head_back_sil'].copy(); B[620:]=False
best=None
for ds in np.linspace(0.90,1.12,23):
  for dx in np.arange(-0.02,0.021,0.002):
    for dz in np.arange(-0.03,0.031,0.002):
        sh=dict(SH['head_back']); sh['ortho']=SH['head_back']['ortho']*ds; t=np.array(sh['target']); sh['target']=list(t+np.array([dx,dz,0]))
        p=proj(cam(sh),P); x=np.clip(p[:,0].astype(int),0,1023); y=np.clip(p[:,1].astype(int),0,1023)
        M=np.zeros((1024,1024),np.uint8); M[y,x]=1; M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)).astype(bool); M[620:]=False
        iou=(M&B).sum()/(M|B).sum()
        if best is None or iou>best[0]: best=(iou,ds,dx,dz)
print('best',best)
sh=dict(SH['head_back']); sh['ortho']*=best[1]; sh['target']=list(np.array(sh['target'])+np.array([best[2],best[3],0])); json.dump(sh,open(HD+'/out/backcam.json','w'))
