import json,numpy as np,cv2
from shirtparts import *
from xmg_rig import Rig
from scipy.spatial import cKDTree
src='build/om42a.glb'
g,P0,F,L=load(src);P=posed(src,P0)
pose=json.load(open('../astra_body/audit/ab2/body_cam.json'))[0]['pose']
r=Rig(src,meshes=['MaxShirt']);Q,X=r.fk(pose)
print('joints',[n for n in r.names if any(k in n.lower() for k in ('arm','shoulder','clav'))])
for n in r.names:
    if any(k in n.lower() for k in ('arm','shoulder','clav')):print(n,X[n].round(4))
for k in range(L.max()+1):
    s=L==k
    if s.sum()>20:print(k,s.sum(),'posed x',P[s,0].min().round(3),P[s,0].max().round(3),'y',P[s,1].min().round(3),P[s,1].max().round(3),'z',P[s,2].min().round(3),P[s,2].max().round(3))
E=np.sort(F[:,[0,1,1,2,2,0]].reshape(-1,2),1);u,c=np.unique(E,axis=0,return_counts=True);bnd=u[c==1]
isS=np.isin(L,SLEEVE);isB=np.isin(L,BODY);tb=cKDTree(P[isB]);d,_=tb.query(P)
sb=bnd[isS[bnd[:,0]]&isS[bnd[:,1]]];arm=sb[(d[sb[:,0]]<.006)&(d[sb[:,1]]<.006)]
v=np.unique(arm)
for s in (1,-1):
    q=P[v][np.sign(P[v,0])==s];c=q.mean(0)
    th=np.degrees(np.arctan2(q[:,1]-c[1],q[:,2]-c[2]));o=np.argsort(th)
    print('side',s,'n',len(q),'centre',c.round(3))
    for i in o[::max(1,len(o)//24)]:print('  th %6.1f'%th[i],q[i].round(3))
    # plane fit
    U,S_,Vt=np.linalg.svd(q-c);print('  plane normal',Vt[2].round(3),'rms mm',(S_[2]/np.sqrt(len(q))*1000).round(2))
np.savez('tmp/probe.npz',P=P,F=F,L=L,arm=arm)
