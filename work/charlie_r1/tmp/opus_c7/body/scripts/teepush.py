"""teepush.py SRC OUT mm y_full y_zero : push tee front (bind space, +z facing) forward by mm below y_full, ramp to 0 at y_zero (above)"""
import sys
from pathlib import Path
import numpy as np
H=Path(__file__).resolve().parents[1];O=H.parents[1]/'opus_c3'
sys.path.insert(0,str(O));import glbpose
from male.xcc_glb import GLB
src,out,mm,yf,yz=sys.argv[1],sys.argv[2],float(sys.argv[3])/1000,float(sys.argv[4]),float(sys.argv[5])
d=glbpose.load(src,meshes=['suit04_tee']);p=d['meshes']['suit04_tee'][0];V0=p['V'].astype(np.float64);V=V0.copy()
b=GLB(src);pr=next(m for m in b.J['meshes'] if m['name']=='suit04_tee')['primitives'];assert len(pr)==1;at=pr[0]['attributes']
N=b.get(at['NORMAL']).astype(np.float64);assert np.allclose(b.get(at['POSITION']),V0,atol=1e-6)
def sm(a,b_,x):t=np.clip((x-a)/(b_-a),0,1);return t*t*(3-2*t)
zc=np.median(V0[(V0[:,1]>.95)&(V0[:,1]<1.05),2])
wy=1-sm(yf,yz,V0[:,1]); wz=sm(zc,zc+.04,V0[:,2]); wn=np.clip(N[:,2],0,1)**.5
# keep sleeves/arms out: |x| < .17
wx=1-sm(.13,.17,abs(V0[:,0]))
dz=mm*wy*wz*wn*wx;V[:,2]+=dz
print('moved',int((dz>1e-4).sum()),len(V),'max mm %.1f'%(dz.max()*1000),'zc %.3f'%zc)
F=p['F']
def norm(v):
    _,inv=np.unique(np.round(v,6),axis=0,return_inverse=True);inv=inv.ravel()
    fn=np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]]);n=np.zeros((inv.max()+1,3))
    for c in range(3):np.add.at(n,inv[F[:,c]],fn)
    return (n/np.maximum(1e-10,np.linalg.norm(n,axis=1,keepdims=True)))[inv]
n=N+norm(V)-norm(V0);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
b.put(at['POSITION'],V);b.put(at['NORMAL'],n);b.save(out);print('ok')
