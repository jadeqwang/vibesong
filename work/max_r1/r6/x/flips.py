import sys; sys.path.insert(0,'/home/jade/Documents/vibesong/work/max_r1/tools'); import numpy as np, geoclean
V0,tri,A,N0,_=geoclean.topo()
st=np.load('/home/jade/Documents/vibesong/work/max_r1/build/r6b0_fit.npz'); V=st['Vb'].astype(float); Vn=np.load('/home/jade/Documents/vibesong/work/max_r1/tmp/x6_dry_V.npy')
wE=np.clip(np.load('/home/jade/Documents/vibesong/work/max_r1/build/r13d_base.npz',allow_pickle=True)['Body/w_ears'],0,1)
fn=np.cross(V[tri[:,1]]-V[tri[:,0]],V[tri[:,2]]-V[tri[:,0]]); fn2=np.cross(Vn[tri[:,1]]-Vn[tri[:,0]],Vn[tri[:,2]]-Vn[tri[:,0]])
c=(fn*fn2).sum(1)/(np.linalg.norm(fn,axis=1)*np.linalg.norm(fn2,axis=1)+1e-15)
mv=np.linalg.norm(Vn-V,axis=1)[tri].max(1)>1e-6
for i in np.nonzero(mv&(c<0))[0]:
  ctr=V[tri[i]].mean(0); n=fn[i]/np.linalg.norm(fn[i])
  print(i,(ctr*1000).round(1),'n',n.round(2),'cos',round(c[i],2),'wE',wE[tri[i]].round(2))
