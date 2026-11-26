import json, sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d=json.load(open(sys.argv[1]+'/springs.json')); ts=sorted(d,key=float); keys=sorted({k for t in ts for k in d[t]})
fig,ax=plt.subplots(len(keys)//2+1,2,figsize=(14,2.2*(len(keys)//2+1))); ax=ax.ravel()
for i,k in enumerate(keys): ax[i].plot([float(t) for t in ts],[d[t].get(k,0) for t in ts],'.-',ms=3); ax[i].set_title(k,fontsize=8); ax[i].axvline(84.35,color='r',lw=0.5)
plt.tight_layout(); plt.savefig(sys.argv[1]+'_plot.png',dpi=70)
