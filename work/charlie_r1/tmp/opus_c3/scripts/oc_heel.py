"""oc boots tag: widen the heel (sole + lower heel counter) about each station's midline so the heel reads nearly as wide as
the forefoot from behind, as drawn. usage: oc_heel.py SRC OUT GAIN [T_FULL=-.03] [T_ZERO=.07] [Y_FADE=.06]"""
import sys;sys.path.insert(0,'.')
import numpy as np
from ac_finish import *
from ac10_fit import root,mats,apply
a=sys.argv;src,out,g=a[1],a[2],float(a[3]);tf=float(a[4]) if len(a)>4 else -.03;tz=float(a[5]) if len(a)>5 else .07;yf=float(a[6]) if len(a)>6 else .06
b=GLB(src);pr=next(m for m in b.J['meshes'] if m['name']=='boots_work')['primitives'][0];A=pr['attributes']
v=b.get(A['POSITION']).astype(float);j=b.get(A['JOINTS_0']);w=b.get(A['WEIGHTS_0']);m=mats(dict(J=j,W=w),root);q=apply(v,m);o=q.copy()
f=b.get(pr['indices']).reshape(-1,3)
for sg in (-1,1):
    foot=np.array([sg*.25,0,.968]);foot/=np.linalg.norm(foot);lat=np.array([foot[2],0,-foot[0]]);anchor=np.array([sg*.137,0,-.013])
    T=(q-anchor)@foot;L=(q-anchor)@lat;sel=q[:,0]*sg>0
    # per-station midline from the low part of the boot
    st=np.linspace(-.09,.21,31);mid=[]
    for t in st:
        s=sel&(abs(T-t)<.012)&(q[:,1]<.02);mid.append((L[s].min()+L[s].max())/2 if s.sum()>3 else np.nan)
    mid=np.array(mid);ok=~np.isnan(mid);lm=np.interp(T,st[ok],mid[ok])
    wt=(1-ease(tf,tz,T))*(1-ease(.012,yf,q[:,1]))*sel
    o+=lat[None,:]*((L-lm)*(g-1)*wt)[:,None]
new=apply(o,np.linalg.inv(m));n=b.get(A['NORMAL']).astype(float);n1=n+weld_norm(new,f)-weld_norm(v,f);n1/=np.maximum(1e-9,np.linalg.norm(n1,axis=1,keepdims=True))
b.put(A['POSITION'],new.astype(np.float32));b.put(A['NORMAL'],n1.astype(np.float32));b.save(out)
print('moved>1mm',int((np.linalg.norm(o-q,axis=1)>.001).sum()),'max mm',round(np.linalg.norm(o-q,axis=1).max()*1000,1))
