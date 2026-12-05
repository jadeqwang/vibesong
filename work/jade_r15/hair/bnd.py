import numpy as np, sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from collections import defaultdict
d=np.load(sys.argv[1]); v=d['JadeHair_v']; t=d['JadeHair_t']
e=np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1)
u,c=np.unique(e,axis=0,return_counts=True); b=u[c==1]; print('bnd',len(b),'nonmanifold',(c>2).sum())
adj=defaultdict(list)
for a,bb in b: adj[a].append(bb); adj[bb].append(a)
seen=set(); loops=[]
for s in adj:
    if s in seen: continue
    st=[s]; seen.add(s); comp=[]
    while st:
        a=st.pop(); comp.append(a)
        for n in adj[a]:
            if n not in seen: seen.add(n); st.append(n)
    loops.append(comp)
loops.sort(key=len,reverse=True)
for l in loops[:15]: print(len(l), v[l].min(0).round(3), v[l].max(0).round(3))
print('nloops',len(loops))
fig,ax=plt.subplots(1,3,figsize=(30,12))
bv=d['Body_v']; bv=bv[bv[:,2]>1.3]
for a,(i,j) in zip(ax,((0,2),(1,2),(0,1))):
    a.plot(bv[:,i],bv[:,j],'.',c='orange',ms=1)
    for k,l in enumerate(loops[:10]):
        a.plot(v[l,i],v[l,j],'.',ms=3,label=f'{k}:{len(l)}')
    a.set_aspect('equal'); a.legend(); a.grid(alpha=.3)
plt.tight_layout(); plt.savefig(sys.argv[2],dpi=45)
