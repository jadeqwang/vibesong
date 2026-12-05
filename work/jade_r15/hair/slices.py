import numpy as np, sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
f=sys.argv[1]; out=sys.argv[2]
d=np.load(f)
def seg(v,t,axis,val):
    # triangle-plane intersections
    s=v[t][:,:,axis]-val; segs=[]
    for i in range(3):
        a=s[:,i]; b=s[:,(i+1)%3]
    m=(s.min(1)<0)&(s.max(1)>0); T=t[m]; S=s[m]; P=[]
    for tri,ss in zip(T,S):
        pts=[]
        for i in range(3):
            a,b=ss[i],ss[(i+1)%3]
            if (a<0)!=(b<0):
                k=a/(a-b); pts.append(v[tri[i]]*(1-k)+v[tri[(i+1)%3]]*k)
        if len(pts)==2: P.append(pts)
    return np.array(P)
zs=[1.60,1.57,1.54,1.51,1.48,1.45,1.42,1.39]
fig,ax=plt.subplots(2,6,figsize=(36,12))
for a,z in zip(ax.flat[:8],zs):
    for n,c in (('Body','tab:orange'),('JadeHair','k')):
        P=seg(d[n+'_v'],d[n+'_t'],2,z)
        if len(P): a.plot(P[:,:,0].T,P[:,:,1].T,c,lw=0.6)
    a.set_title(f'z={z}'); a.set_aspect('equal'); a.set_xlim(-.16,.16); a.set_ylim(-.14,.2); a.invert_yaxis(); a.grid(alpha=.3)
for a,x in zip(ax.flat[8:],[0.0,0.03,0.06,0.09]):
    for n,c in (('Body','tab:orange'),('JadeHair','k')):
        P=seg(d[n+'_v'],d[n+'_t'],0,x)
        if len(P): a.plot(P[:,:,1].T,P[:,:,2].T,c,lw=0.6)
    a.set_title(f'x={x}'); a.set_aspect('equal'); a.set_xlim(-.14,.2); a.set_ylim(1.33,1.67); a.grid(alpha=.3)
plt.tight_layout(); plt.savefig(out,dpi=50)
