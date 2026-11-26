import sys, numpy as np
sys.path.insert(0,'.'); from dec import load
m,p,occ,ex,col=load('jade')
c=col.astype(int); r,g,b=c[...,0],c[...,1],c[...,2]
mx=c.max(-1); mn=c.min(-1); sat=mx-mn
X,Y,Z=np.indices(occ.shape)
pen=ex&(sat>70)&(Y>60)&(X<40)
print('pencil exposed vox', pen.sum())
for side in (Z<35, Z>=35):
    P=np.argwhere(pen&side).astype(float)
    mu=P.mean(0); U,S,Vt=np.linalg.svd(P-mu); d=Vt[0]
    t=(P-mu)@d; a=mu+d*t.min(); bb=mu+d*t.max()
    perp=np.linalg.norm((P-mu)-np.outer(t,d),axis=1)
    print('n',len(P),'A',a.round(1),'B',bb.round(1),'r max',perp.max().round(2),'r95',np.percentile(perp,95).round(2))
