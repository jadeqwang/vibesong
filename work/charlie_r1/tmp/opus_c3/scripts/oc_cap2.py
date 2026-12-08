"""oc head tag v2: droop the cap's rear band (front/brim z>Z0 untouched, crown top nearly fixed) and tuck the hair under the
new shell (hair points inside the cap's angular footprint pulled radially to the cap inner radius - GAP).
usage: oc_cap2.py SRC OUT DROP_m [Z0=.04] [Z1=-.12] [GAP=.004]"""
import sys;sys.path.insert(0,'.')
import numpy as np
from male.xcc_glb import GLB
from ac_sculpt import weld_norm
a=sys.argv;src,out,D=a[1],a[2],float(a[3]);z0=float(a[4]) if len(a)>4 else .04;z1=float(a[5]) if len(a)>5 else -.12;gap=float(a[6]) if len(a)>6 else .004
def ease(lo,hi,v):u=np.clip((v-lo)/(hi-lo),0,1);return u*u*(3-2*u)
b=GLB(src)
def prims(n):return next(m for m in b.J['meshes'] if m['name']==n)['primitives']
cp=prims('cap')[0];CA=cp['attributes'];cv=b.get(CA['POSITION']).astype(float);cn=b.get(CA['NORMAL']).astype(float)
ymin,ymax=cv[:,1].min(),cv[:,1].max()
w=ease(z0,z1,cv[:,2])*(1-ease(ymin+.03,ymax-.005,cv[:,1])*.85)
cv2_=cv.copy();cv2_[:,1]-=D*w
# keep the slight inward curl: rear band also tucks in a little toward the head as it drops
cv2_[:,2]+=D*.25*w*ease(z0,z1,cv[:,2])
cf=b.get(cp['indices']).reshape(-1,3)
cn2=cn+(weld_norm(cv2_,cf)-weld_norm(cv,cf))*np.clip(D*w/.001,0,1)[:,None];cn2/=np.linalg.norm(cn2,axis=1,keepdims=True)
b.put(CA['POSITION'],cv2_.astype(np.float32));b.put(CA['NORMAL'],cn2.astype(np.float32))
# angular footprint of the new cap around a head centre: per (azimuth, elevation) bin the inner radius and lowest elevation
c=np.array([0,1.47,0.0])
def sph(p):
    d=p-c;r=np.linalg.norm(d,axis=1);return np.arctan2(d[:,0],d[:,2]),np.arcsin(d[:,1]/r),r
ca,ce,cr=sph(cv2_)
NA=72;abin=lambda t:((t+np.pi)/(2*np.pi)*NA).astype(int)%NA
low=np.full(NA,9.);rin=np.full(NA,9.)
for k,e,r in zip(abin(ca),ce,cr):low[k]=min(low[k],e);rin[k]=min(rin[k],r)
low=np.minimum(low,np.minimum(np.roll(low,1),np.roll(low,-1)))
moved=0
for nm in ('fringe','CharlieRightCurlEnds'):
    for p in prims(nm):
        A_=p['attributes'];v=b.get(A_['POSITION']).astype(float);ha,he,hr=sph(v);k=abin(ha)
        # only hair that sits under the cap's rear/side footprint and outside its inner shell
        inside=(he>low[k]+.02)&(ha.__abs__()>np.radians(110))
        lim=rin[k]-gap;over=inside&(hr>lim)
        if over.any():
            d=v-c;s=np.where(over,lim/hr,1.);v2=c+d*s[:,None]
            b.put(A_['POSITION'],v2.astype(np.float32));moved+=int(over.sum())
b.save(out);print('cap moved',int((D*w>.001).sum()),'max',round(D*w.max()*1000,1),'mm; hair verts tucked',moved)
