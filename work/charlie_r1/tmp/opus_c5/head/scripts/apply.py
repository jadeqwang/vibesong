"""apply.py SRC OUT PARAMS.json : apply the cap/hair deformation to the GLB (positions + normals via field Jacobian)."""
import sys,json;sys.path.insert(0,'scripts');sys.path.insert(0,'.')
import numpy as np
from male.xcc_glb import GLB
from deform import *
src,out,pf=sys.argv[1:4];p=dict(DEF);p.update(json.load(open(pf)))
b=GLB(src)
def prims(n):return next(m for m in b.J['meshes'] if m['name']==n)['primitives']
cv0=b.get(prims('cap')[0]['attributes']['POSITION']).astype(float)
CLAMP=p.get('clamp',0)
if CLAMP:
    bp=prims('Body')[0]['attributes'];sk=Skull(b.get(bp['POSITION']).astype(float),b.get(bp['NORMAL']).astype(float),CLAMP)
def doit(pr,fn):
    A=pr['attributes'];V=b.get(A['POSITION']).astype(float);V2=fn(V)
    if 'NORMAL' in A:
        N=b.get(A['NORMAL']).astype(float);e=1e-4;J=np.zeros((len(V),3,3))
        for k in range(3):
            dv=np.zeros(3);dv[k]=e;J[:,:,k]=(fn(V+dv)-fn(V-dv))/(2*e)
        N2=np.einsum('nji,nj->ni',np.linalg.inv(J),N);N2/=np.linalg.norm(N2,axis=1,keepdims=True)
        same=(np.abs(V2-V).max(1)<1e-7)&(np.abs(J-np.eye(3)).max((1,2))<1e-6);N2[same]=N[same];print('  unmoved verts keep normals',int(same.sum()),'/',len(V))
        b.put(A['NORMAL'],N2.astype(np.float32))
    b.put(A['POSITION'],V2.astype(np.float32));return np.abs(V2-V).max()
PR=None
if p.get('prot'):
    bp=prims('Body')[0]['attributes'];PR=Protect(b.get(bp['POSITION']).astype(float),*p['prot'])
def wrap0(fn):return protected(fn,PR) if PR else fn
def wrap1(fn):return capfreeze(wrap0(fn),*p['hairfreeze']) if p.get('hairfreeze') else wrap0(fn)
def wrap(fn):
    f=wrap1(fn)
    if p.get('yfreeze'):f=yfreeze(f,*p['yfreeze']) if len(p['yfreeze'])==2 else yxfreeze(f,*p['yfreeze'])
    return f
print('cap max move mm',round(1000*doit(prims('cap')[0],wrap(capfreeze(lambda V:apply_cap(V,p),*p['capfreeze']) if p.get('capfreeze') else (lambda V:apply_cap(V,p)))),1))
for n in ('fringe','CharlieRightCurlEnds'):
    for k,pr in enumerate(prims(n)):print(n,k,'max move mm',round(1000*doit(pr,wrap((lambda V:apply_hair_c(V,p,cv0,sk)) if CLAMP else (lambda V:apply_hair(V,p,cv0)))),1))
# accessor min/max for POSITION must stay valid
for acc in b.J['accessors']:pass
b.save(out)
