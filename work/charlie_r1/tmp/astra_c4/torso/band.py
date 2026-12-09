"""Replace the cut edge with a skinned folded and stitched tee hem using the existing material."""
import os
import tempfile
import cv2
from scipy.spatial import cKDTree
from fit import *
from ac_finish import access
from ac_fabric import image_for,put_image
import righem

def ordered_rim(v,f):
    u,w=np.unique(np.round(v,6),axis=0,return_inverse=True);w=w.ravel()
    edges=f[:,[0,1,1,2,2,0]].reshape(-1,2)
    _,ix,count=np.unique(np.sort(w[edges],1),axis=0,return_index=True,return_counts=True)
    edge=edges[ix[count==1]];edge=edge[v[edge,1].max(1)<.9]
    successor={w[a]:(w[b],a) for a,b in edge}
    start=min(successor,key=lambda ix:abs(np.arctan2(u[ix,0],-u[ix,2]-.006)))
    k=start;ring=[]
    while True:
        k,a=successor[k];ring.append(a)
        if k==start:break
    assert len(ring)==len(edge)
    return np.array(ring)
def edge_height(v,rim,points):
    return np.interp(azimuth(points),azimuth(v[rim]),v[rim,1],period=2*np.pi)
def texture(b,pr,old,ring,uvals,uv_strip):
    tex=image_for(b,'XCC_Tee');h,w=tex.shape[:2];uv=b.get(pr['attributes']['TEXCOORD_0'])
    f=b.get(pr['indices']).reshape(-1,3);f=f[(old[f,1].min(1)<.90)]
    tri,bary,_=raster(np.c_[uv*[w,h]-.5,np.zeros(len(uv))],f,int(np.ceil(uv[:,1].max()*h+1)),w)
    y,x=np.nonzero(tri>=0);pos=np.einsum('nk,nkj->nj',bary[y,x],old[f[tri[y,x]]]);dh=pos[:,1]-edge_height(old,ring,pos)
    sel=(dh>.008)&(dh<.046)
    az=azimuth(pos[sel]);tree=cKDTree(np.c_[np.sin(az)*.14,np.cos(az)*.14,dh[sel]])
    u0,u1,v0,v1=uv_strip
    xx=np.arange(int(u0*w)-12,int(u1*w)+14);yy=np.arange(int(v0*h)-12,int(v1*h)+14)
    t=np.clip(((xx+.5)/w-u0)/(u1-u0),0,1)
    az=np.interp(t,uvals,np.unwrap(azimuth(old[np.r_[ring,ring[0]]])))
    row=np.clip(((yy+.5)/h-v0)/(v1-v0),0,1)
    aq=np.broadcast_to(az,(len(yy),len(xx)));dt=np.broadcast_to(.036-.017*row[:,None],aq.shape)
    _,k=tree.query(np.stack([np.sin(aq)*.14,np.cos(aq)*.14,dt],2))
    colors=tex[y[sel][k],x[sel][k]].astype(float)
    # Keep the same cotton but avoid repeating large drape shadows directly on its folded return.
    mean=cv2.GaussianBlur(colors,(0,0),2.0)
    colors=.62*colors+.38*mean
    yy01=row[:,None]
    dark=np.exp(-.5*((yy01-.17)/.040)**2)
    light=np.exp(-.5*((yy01-.25)/.046)**2)
    thread=np.maximum(0,np.cos(2*np.pi*(t[None,:]*268+.2)))**3
    tint=1-.14*dark+.065*light+.07*thread*dark-.09*np.exp(-.5*((yy01-1.0)/.07)**2)
    tex[yy[:,None],xx[None,:]]=np.clip(colors*tint[...,None]+.5,0,255).astype('uint8')
    put_image(b,'XCC_Tee',tex)
def band(src,out,config):
    # Position and joint fit run first. Keep the clean rim topology until the final sewing operation.
    with tempfile.TemporaryDirectory() as job:
        shaped=Path(job)/'shaped.glb';righem.make(src,str(shaped),config);b=GLB(shaped)
    pr=next(m for m in b.J['meshes'] if m['name']=='suit04_tee')['primitives'][0]
    at=pr['attributes'];v=b.get(at['POSITION']);old=v.astype(float)
    f=b.get(pr['indices']).reshape(-1,3);ring=ordered_rim(old,f)
    delta=old[:,1]-edge_height(old,ring,old);H=.0170
    # Move the open edge up so the new band replaces the lowest 17 mm of cloth.
    wt=1-ease(.0,.073,delta)
    side=np.sin(azimuth(old))**4
    original=old.copy()
    original[:,1]+=H*wt
    radial=old.copy();radial[:,1]=0;radial[:,2]+=.006
    radial/=np.maximum(1e-8,np.linalg.norm(radial,axis=1,keepdims=True))
    inward=.0048*side*wt
    original-=radial*inward[:,None]
    rid=np.r_[ring,ring[0]];xy=original[rid][:,[0,2]]
    span=np.r_[0,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))];span/=span[-1]
    u0,u1,v0,v1=.05,.95,.58,.607
    texture(b,pr,old,ring,span,(u0,u1,v0,v1))
    rg=[];vs=[original];UV=[b.get(at['TEXCOORD_0'])];js=[b.get(at['JOINTS_0'])];ws=[b.get(at['WEIGHTS_0'])]
    # A shallow groove marks the stitching; bottom edge rolls under and turns up inside.
    for t,offset in [(0,0),(.15,-.00065),(.27,.00015),(.83,.00055),(.96,.00030),(1,-.00015),(.985,-.0009),(.92,-.0018),(.67,-.0022)]:
        rr=np.arange(len(rid))+sum(len(x) for x in vs);rg.append(rr)
        pt=original[rid]+radial[rid]*offset;pt[:,1]-=H*t;vs.append(pt)
        UV.append(np.c_[u0+span*(u1-u0),np.full(len(span),v0+(v1-v0)*t)])
        js.append(js[0][rid]);ws.append(ws[0][rid])
    faces=[f]
    for a,c in zip(rg[:-1],rg[1:]):
        faces.extend([np.stack([a[1:],a[:-1],c[:-1]],1),np.stack([a[1:],c[:-1],c[1:]],1)])
    V=np.vstack(vs);F=np.vstack(faces);n=normals(V,F);old_n=b.get(at['NORMAL']);old_delta=n[:len(old)]-normals(old,f)
    fixed=old_n+old_delta;fixed/=np.maximum(1e-8,np.linalg.norm(fixed,axis=1,keepdims=True))
    changed=np.linalg.norm(old_delta,axis=1)>1e-8;n[:len(old)]=np.where(changed[:,None],fixed,old_n)
    for k,vals,typ,ct,dt in [('POSITION',V,'VEC3',5126,'f4'),('NORMAL',n,'VEC3',5126,'f4'),('TEXCOORD_0',np.vstack(UV),'VEC2',5126,'f4'),('JOINTS_0',np.vstack(js),'VEC4',5123,'u2'),('WEIGHTS_0',np.vstack(ws),'VEC4',5126,'f4')]:
        at[k]=access(b,np.asarray(vals,dtype=dt),typ,ct,34962)
    pr['indices']=access(b,F.astype('u4').reshape(-1,1),'SCALAR',5125,34963)
    b.save(out)
if __name__=='__main__':band(*sys.argv[1:4])
