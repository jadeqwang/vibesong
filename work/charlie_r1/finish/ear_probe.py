from pathlib import Path
import sys,json
import numpy as np,cv2
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'hair'))
from score import project,render
d=np.load(root/'build/o797_base.npz');V=d['Body/V'];T=d['Body/tri'];mat=d['Body/tri_mat'];mats=d['Body/mats'];print(mats)
s=json.load(open(root/'build/o797_shots.json'))[1]
P=project(s,V);pp=P[T];a=pp[:,1,:2]-pp[:,0,:2];b=pp[:,2,:2]-pp[:,0,:2]
keep=np.flatnonzero(a[:,0]*b[:,1]-a[:,1]*b[:,0]<0)
dep,idx,w=render(P,T[keep]);idx=keep[idx];mm=mat[idx]
im=cv2.imread(str(root/'metric/out/o797/head_q34_l.png'))
pix=im.copy();lines=cv2.morphologyEx(mm.astype('uint8'),cv2.MORPH_GRADIENT,np.ones((3,3),'uint8'))>0
pix[lines]=[240,200,5]
e=d['Body/w_ears'][T[idx]].mean(-1)>.5;e=cv2.morphologyEx(e.astype('uint8'),cv2.MORPH_GRADIENT,np.ones((3,3),'uint8'))>0
pix[e]=[50,130,243]
ys,xs=350,625
snap=lambda x: cv2.resize(x[ys:530,xs:760],(338,450),interpolation=cv2.INTER_NEAREST)
real=cv2.imread(str(root.parents[1]/'assets/concepts/charlie_turn_r1/head_q34_l.png'))
grid=im.copy()
for x in range(630,760,10):
    cv2.line(grid,(x,350),(x,529),(80,170,120),1);cv2.putText(grid,str(x),(x,360),0,.19,(250,250,250),1)
for y in range(370,530,10):
    cv2.line(grid,(625,y),(759,y),(80,170,120),1);cv2.putText(grid,str(y),(625,y),0,.19,(250,250,250),1)
cv2.imwrite(str(root/'finish/ear_material.jpg'),np.hstack([snap(real),snap(im),snap(pix),snap(grid)]))
np.savez(root/'finish/ear_pixels.npz',idx=idx[350:530,625:760],dep=dep[350:530,625:760],w=w[350:530,625:760])
