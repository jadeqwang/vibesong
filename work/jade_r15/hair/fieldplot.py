import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d=np.load('field.npz'); S=d['S']; lab=d['lab']
fig,ax=plt.subplots(1,4,figsize=(40,11))
for a,(i,j,s) in zip(ax,((0,2,d['N'][:,1]<-0.2),(1,2,d['N'][:,0]>0.3),(1,2,d['N'][:,0]<-0.3),(0,1,d['N'][:,2]>0.3))):
    a.scatter(S[s,i],S[s,j],c=np.array(['gray','orange','k'])[lab[s]],s=2); a.set_aspect('equal'); a.grid(alpha=.3)
plt.tight_layout(); plt.savefig('field.png',dpi=40)
