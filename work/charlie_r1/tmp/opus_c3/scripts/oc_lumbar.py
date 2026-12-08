"""oc lumbar tag: pull the tee's lower back toward the body (bind space), keeping >= CLR clearance over body proxy + jeans.
usage: oc_lumbar.py SRC OUT AMP_m [YC=0.905] [SY=0.045] [CLR=0.010]"""
import sys;sys.path.insert(0,'.')
import numpy as np
from male.xcc_glb import GLB
from ac_sculpt import weld_norm
a=sys.argv;src,out,A=a[1],a[2],float(a[3]);yc=float(a[4]) if len(a)>4 else .905;sy=float(a[5]) if len(a)>5 else .045;clr=float(a[6]) if len(a)>6 else .010
b=GLB(src)
def prim(n):return next(m for m in b.J['meshes'] if m['name']==n)['primitives']
tp=prim('suit04_tee');A0=tp[0]['attributes'];v=b.get(A0['POSITION']).astype(float)
under=np.vstack([b.get(1504),b.get(prim('suit04_jeans')[0]['attributes']['POSITION'])]).astype(float)
cz=-.005
def polar(p):return np.arctan2(p[:,0],p[:,2]-cz),np.hypot(p[:,0],p[:,2]-cz)
ua,ur=polar(under);ta,tr=polar(v)
# radial envelope of the body+jeans in (y,az) bins
yb=lambda y:np.floor(y/.01).astype(int);ab=lambda t:np.floor((t+np.pi)/np.radians(8)).astype(int)
env={}
for k1,k2,r in zip(yb(under[:,1]),ab(ua),ur):
    for d1 in (-1,0,1):
        for d2 in (-1,0,1):
            key=(k1+d1,(k2+d2)%45);env[key]=max(env.get(key,0),r)
floor=np.array([env.get((p,q),0) for p,q in zip(yb(v[:,1]),ab(ta))])+clr
back=np.clip(-np.cos(ta),0,1)**1.5
want=A*np.exp(-.5*((v[:,1]-yc)/sy)**2)*back
newr=np.maximum(tr-want,np.maximum(floor,np.minimum(tr,floor)))   # never push inward past floor; never push outward
newr=np.minimum(newr,tr)
moved=tr-newr
v2=v.copy();v2[:,0]=np.sin(ta)*newr;v2[:,2]=np.cos(ta)*newr+cz
f=np.vstack([b.get(p['indices']).reshape(-1,3) for p in tp if p['attributes']['POSITION']==A0['POSITION']])
n0=b.get(A0['NORMAL']).astype(float);n1=weld_norm(v2,f);n0w=weld_norm(v,f)
# apply only the normal *change* from the geometry edit, so the original normal detail is preserved elsewhere
wt=np.clip(moved/.002,0,1)[:,None]
nn=n0+(n1-n0w)*wt;nn/=np.linalg.norm(nn,axis=1,keepdims=True)
b.put(A0['POSITION'],v2.astype(np.float32));b.put(A0['NORMAL'],nn.astype(np.float32));b.save(out)
print('moved>1mm',int((moved>.001).sum()),'max_mm',round(moved.max()*1000,1),'clamped',int(((tr-want)<floor).sum()&0xffffffff))
