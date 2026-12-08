"""oc shoulder tag: settle the tee's yoke onto the shoulders (bind space). The collar (|x|<.085) is untouched.
usage: oc_shoulder.py SRC OUT AMP_m [XC=.145] [SX=.035] [CLR=.008]"""
import sys;sys.path.insert(0,'.')
import numpy as np
from male.xcc_glb import GLB
from ac_sculpt import weld_norm
a=sys.argv;src,out,A=a[1],a[2],float(a[3]);xc=float(a[4]) if len(a)>4 else .145;sx=float(a[5]) if len(a)>5 else .035;clr=float(a[6]) if len(a)>6 else .008
def ease(lo,hi,v):u=np.clip((v-lo)/(hi-lo),0,1);return u*u*(3-2*u)
b=GLB(src);tp=next(m for m in b.J['meshes'] if m['name']=='suit04_tee')['primitives'];A0=tp[0]['attributes']
v=b.get(A0['POSITION']).astype(float);body=np.vstack([b.get(1504),b.get(1552)]).astype(float)
# body top-surface height in 1cm (x,z) bins, dilated by one bin
k=lambda p:(np.floor(p[:,0]/.01).astype(int),np.floor(p[:,2]/.01).astype(int))
top={};bx,bz=k(body)
for i,j,y in zip(bx,bz,body[:,1]):
    for di in (-1,0,1):
        for dj in (-1,0,1):top[(i+di,j+dj)]=max(top.get((i+di,j+dj),-9),y)
tx,tz=k(v);floor=np.array([top.get((i,j),-9) for i,j in zip(tx,tz)])+clr
ax=abs(v[:,0])
want=A*np.exp(-.5*((ax-xc)/sx)**2)*ease(.085,.11,ax)*ease(1.20,1.26,v[:,1])
# only lower points that sit above the body there (upper yoke); never below floor
newy=np.where(floor>-5,np.maximum(v[:,1]-want,np.minimum(v[:,1],floor)),v[:,1])
f=np.vstack([b.get(p['indices']).reshape(-1,3) for p in tp if p['attributes']['POSITION']==A0['POSITION']])
moved=v[:,1]-newy
# smooth the displacement over the welded mesh so the clamp leaves no steps (Laplacian relaxation, 60 passes)
_,wi=np.unique(np.round(v,6),axis=0,return_inverse=True);wi=wi.ravel();nW=wi.max()+1
e=np.vstack([wi[f][:,[0,1]],wi[f][:,[1,2]],wi[f][:,[2,0]]]);e=np.vstack([e,e[:,::-1]])
dw=np.zeros(nW);np.maximum.at(dw,wi,moved);deg=np.bincount(e[:,0],minlength=nW).astype(float)
for _ in range(int(a[7]) if len(a)>7 else 60):
    acc=np.bincount(e[:,0],weights=dw[e[:,1]],minlength=nW);dw=.5*dw+.5*acc/np.maximum(deg,1)
dw*=ease(.085,.11,np.bincount(wi,weights=ax,minlength=nW)/np.bincount(wi,minlength=nW))
moved=dw[wi];newy=v[:,1]-moved;v2=v.copy();v2[:,1]=newy
n0=b.get(A0['NORMAL']).astype(float);wt=np.clip(moved/.002,0,1)[:,None]
nn=n0+(weld_norm(v2,f)-weld_norm(v,f))*wt;nn/=np.linalg.norm(nn,axis=1,keepdims=True)
b.put(A0['POSITION'],v2.astype(np.float32));b.put(A0['NORMAL'],nn.astype(np.float32));b.save(out)
print('moved>1mm',int((moved>.001).sum()),'max_mm',round(moved.max()*1000,1),'collar-zone moved',int((moved[ax<.085]>0).sum()))
