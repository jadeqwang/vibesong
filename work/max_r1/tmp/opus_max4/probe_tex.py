import numpy as np,cv2
from shirtparts import *
from scipy.spatial import cKDTree
g,P,F,L=load('../astra_max3/build/am50s.glb')
tex=read(g,image_ref(g,'MaxShirt'))
E=np.sort(F[:,[0,1,1,2,2,0]].reshape(-1,2),1);u,c=np.unique(E,axis=0,return_counts=True);bnd=u[c==1]
isS=np.isin(L,SLEEVE);isB=np.isin(L,BODY)
tb=cKDTree(P[isB]);d,_=tb.query(P)
sb=bnd[isS[bnd[:,0]]&isS[bnd[:,1]]]
arm=sb[(d[sb[:,0]]<.006)&(d[sb[:,1]]<.006)]
print('sleeve bnd edges',len(sb),'armhole edges',len(arm))
v=np.unique(arm);print('armhole verts',len(v));pv=P[v];
for side in [1,-1]:
  q=pv[np.sign(pv[:,0])==side];print(side,'x',q[:,0].min(),q[:,0].max(),'y',q[:,1].min(),q[:,1].max(),'z',q[:,2].min(),q[:,2].max())
  print(' centre',q.mean(0))
print('gap stats armhole verts to body', np.percentile(d[v],[50,90,100]))
np.save('tmp/armhole_edges.npy',arm)
