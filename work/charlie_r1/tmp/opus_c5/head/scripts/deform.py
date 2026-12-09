"""Smooth head-local deformation field for cap and hair (bind space, m). Params dict:
 szf,szr: z scale of the cap front/rear of zc; zc; sx: x scale (rear-weighted), sxa: global x scale on cap;
 df,dr,dm: drop of the cap lower rim at front/rear/everywhere (m), top fixed;
 hz: rear-hair z compression factor behind zh; hx: rear-hair x compression; hy0: hair-compression fade-out height (below: no compression).
Hair inside/near the cap follows the cap field (weight 1 above the local rim, 0 at RIM_FADE below)."""
import numpy as np
YTOP,YRIM=1.652,1.515
def ss(lo,hi,v):u=np.clip((v-lo)/(hi-lo),0,1);return u*u*(3-2*u)
DEF=dict(szf=1,szr=1,zc=0.0,sx=1,sxa=1,df=0,dr=0,dm=0,hz=1,hx=1,zh=-0.06,hy0=1.43,hy1=1.48,rim_fade=0.035,hfront=1.0)
def capfield(V,p,hairmode=False):
    x,y,z=V[:,0],V[:,1],V[:,2]
    fw=ss(0.0,0.14,z);rw=ss(0.0,-0.13,z)
    h=np.clip((YTOP-y)/(YTOP-YRIM),0,1)
    h=h*h*(3-2*h) if not hairmode else np.clip((YTOP-y)/(YTOP-YRIM),0,1)
    s=np.where(z>p['zc'],p['szf'],p['szr']);dz=(s-1)*(z-p['zc'])
    dx=x*((p['sx']-1)*rw+(p['sxa']-1))
    dy=-(p['df']*fw+p['dr']*rw+p['dm'])*h
    return np.c_[dx,dy,dz]
def apply_cap(V,p):return V+capfield(V,p)
def rimy(cv,ang):
    """local rim height of (original) cap per azimuth bin"""
    az=np.arctan2(cv[:,0],cv[:,2]);NA=36;k=((az+np.pi)/(2*np.pi)*NA).astype(int)%NA
    low=np.full(NA,9.);[low.__setitem__(i,min(low[i],yy)) for i,yy in zip(k,cv[:,1])]
    kk=((ang+np.pi)/(2*np.pi)*NA).astype(int)%NA;return low[kk]
def apply_hair(V,p,cv0):
    x,y,z=V[:,0],V[:,1],V[:,2]
    ry=rimy(cv0,np.arctan2(x,z))
    w=ss(ry-p['rim_fade'],ry,y)
    # protect the front fringe/face region unless hfront
    w=w*(1-(1-p['hfront'])*ss(-0.02,0.06,z))
    d=capfield(V,p,True)*w[:,None]
    # rear hair compression (outer hull pulled in toward the skull), fades out below hy0..hy1
    g=ss(p['hy0'],p['hy1'],y)
    zr=p['zh'];behind=z<zr
    dz=np.where(behind,(p['hz']-1)*(z-zr),0)*g
    dx=x*(p['hx']-1)*ss(0.0,-0.10,z)*g
    return V+d+np.c_[dx,np.zeros_like(dx),dz]
# --- skull clamp (oc5b+): hair may not sink below min(original clearance, MARGIN) over the skull ---
from scipy.spatial import cKDTree
class Skull:
    def __init__(s,V,N,margin=0.004):
        m=(V[:,1]>1.40)&(np.abs(V[:,0])<0.13);s.V=V[m];s.N=N[m]/np.linalg.norm(N[m],axis=1,keepdims=True);s.T=cKDTree(s.V);s.m=margin
    def clamp(s,V0,V2):
        _,k=s.T.query(V0);n=s.N[k];s0=((V0-s.V[k])*n).sum(1)
        _,k2=s.T.query(V2);n2=s.N[k2];s1=((V2-s.V[k2])*n2).sum(1)
        tgt=np.minimum(s0,s.m);push=np.clip(tgt-s1,0,None);push[s0<0]=0
        return V2+push[:,None]*n2
def apply_hair_c(V,p,cv0,sk):return sk.clamp(V,apply_hair(V,p,cv0))
# --- skin-proximity protection (oc5d+): deformation weight 0 within r0 of visible skin (face front, ears, neck), 1 beyond r1 ---
class Protect:
    def __init__(s,V,r0,r1,zface=-0.01,yneck=1.45):
        H=V[(V[:,1]>1.30)&(np.abs(V[:,0])<0.13)]
        face=(H[:,2]>zface)&(H[:,1]>1.40)
        ear=(np.abs(H[:,0])>0.068)&(H[:,1]>1.455)&(H[:,1]<1.54)
        neck=H[:,1]<yneck
        s.P=H[face|ear|neck];s.T=cKDTree(s.P);s.r0,s.r1=r0,r1
    def w(s,V0):d,_=s.T.query(V0);return ss(s.r0,s.r1,d)
def protected(fn,pr):
    def g(V):return V+pr.w(V)[:,None]*(fn(V)-V)
    return g
def capfreeze(fn,a,b):
    """cap only: fade the deformation to 0 toward the front brim (z from a to b)"""
    def g(V):return V+(1-ss(a,b,V[:,2]))[:,None]*(fn(V)-V)
    return g
def yfreeze(fn,a,b):
    """fade deformation to 0 below y=a (full above b)"""
    def g(V):return V+ss(a,b,V[:,1])[:,None]*(fn(V)-V)
    return g
def yxfreeze(fn,a,b,x0,x1):
    """fade deformation to 0 below y=a only at the sides (|x| beyond x0..x1); rear centre stays free"""
    def g(V):w=1-(1-ss(a,b,V[:,1]))*ss(x0,x1,np.abs(V[:,0]));return V+w[:,None]*(fn(V)-V)
    return g
