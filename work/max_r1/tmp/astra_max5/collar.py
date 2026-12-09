"""Turn the free front collar leaves inward around the neck. Anchor the sewn stand."""
import sys
from pathlib import Path
import json
import numpy as np
from scipy.spatial.transform import Rotation
from ab_build import GLB,primitive,ramp

def leaf(src,dst):
    g=GLB(src)
    prim=primitive(g,'MaxShirt')
    att=prim['attributes']
    uv=g.get(att['TEXCOORD_0'])
    p=g.get(att['POSITION']).astype(float)
    f=g.get(prim['indices']).reshape(-1,3)
    panel=(uv[:,0]>1682/2048)&(uv[:,0]<1967/2048)&(uv[:,1]<136/2048)
    assert panel.sum()==585
    # Row 0.03133 is the turned edge of the band. The next five UV
    # stations extend along the returning leaf to the points at 0.06155.
    fall=ramp((uv[:,1]-.03134)/(.06155-.03134))
    front=ramp((p[:,2]+.017)/.056)
    influence=panel*front*np.sqrt(fall)
    # A small inward turn carries the free points forward in profile.
    angle=np.sign(p[:,0])*.24*influence
    x,z=p[:,0],p[:,2]+.016
    new=p.copy()
    new[:,0]=x*np.cos(angle)-z*np.sin(angle)
    new[:,2]=x*np.sin(angle)+z*np.cos(angle)-.016
    new[:,1]+=.005*influence
    changed=influence>0
    new[~changed]=p[~changed]
    def normals(v):
        t=v[f]
        n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
        out=np.zeros_like(v)
        for k in range(3):np.add.at(out,f[:,k],n)
        return out/np.maximum(np.linalg.norm(out,axis=1,keepdims=True),1e-12)
    a,b=[normals(v)[changed] for v in (p,new)]
    axis=np.cross(a,b); length=np.linalg.norm(axis,axis=1)
    angle=np.arctan2(length,(a*b).sum(1))
    rot=Rotation.from_rotvec(axis*(angle/np.maximum(length,1e-12))[:,None])
    n=g.get(att['NORMAL']);n[changed]=rot.apply(n[changed])
    g.put(att['POSITION'],new);g.put(att['NORMAL'],n);g.save(dst)
    print('collar leaf vertices',int(changed.sum()),'max displacement mm',1000*np.linalg.norm(new-p,axis=1).max())
if __name__=='__main__':leaf(*sys.argv[1:3])
