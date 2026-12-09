"""Transport the sewn panel boundary across the existing posed shoulder surface."""
import sys
import numpy as np
import trimesh
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from ab_build import GLB, primitive, ramp

def tailor(src,dst):
    g=GLB(src); pr=primitive(g,'MaxShirt'); at=pr['attributes']
    P,N,J,W=[g.get(at[k]) for k in ('POSITION','NORMAL','JOINTS_0','WEIGHTS_0')]
    F=g.get(pr['indices']).reshape(-1,3)
    _,labels=connected_components(coo_matrix((np.ones(F.size),(F.ravel(),F[:,[1,2,0]].ravel())),shape=(len(P),len(P))),directed=False)
    # The two front panels, back, and upper sleeves are the five main pattern pieces.
    panel=np.zeros(len(P),bool)
    for label in np.unique(labels):
        group=labels==label; xyz=P[group]
        if len(xyz)>100 and (xyz[:,1].min()<.9 or abs(xyz[:,0]).max()>.29):panel[group]=True
    faces=F[panel[F[:,0]]]
    mesh=trimesh.Trimesh(P.copy(),faces,process=False)
    x,y,z=P.T.copy(); a=abs(x)
    weight=ramp((a-.082)/.04)*ramp((.316-a)/.097)*ramp((y-1.115)/.05)
    weight*=.18+.82*ramp((z+.105)/.095)
    move=np.c_[np.sign(x)*.048*weight,-.009*weight,np.zeros(len(x))]
    ids=np.flatnonzero(panel&(weight>.0001))
    # Intersect the original triangles at the new lateral station. A nearest-
    # point walk stalls against the concave front seam and collapses triangles.
    T=P[faces].astype(float); point=[];fi=[]
    for idx in ids:
        target=P[idx]+move[idx];station=target[0]
        tri_ids=np.flatnonzero((T[:,:,0].min(1)<station)&(T[:,:,0].max(1)>=station))
        t=T[tri_ids];u=t[:,[1,2,0]];cut=(t[:,:,0]<station)!=(u[:,:,0]<station)
        k,e=np.where(cut);start=t[k,e];direction=u[k,e]-start
        ends=(start+direction*((station-start[:,0])/direction[:,0])[:,None]).reshape(-1,2,3)
        line=ends[:,1]-ends[:,0]
        frac=np.clip(np.sum((target-ends[:,0])*line,1)/np.maximum(1e-15,(line*line).sum(1)),0,1)
        pts=ends[:,0]+frac[:,None]*line
        best=np.argmin(((pts-target)**2).sum(1))
        point.append(pts[best]);fi.append(tri_ids[best])
    point=np.asarray(point)
    tri=faces[fi]; bary=trimesh.triangles.points_to_barycentric(P[tri],point)
    bary=np.maximum(bary,0);bary/=bary.sum(1)[:,None]
    normal=(N[tri]*bary[:,:,None]).sum(1)
    joints=J[tri];ws=W[tri]*bary[:,:,None]
    for i,v in enumerate(ids):
        weights=np.bincount(joints[i].ravel(),weights=ws[i].ravel(),minlength=64)
        jj=np.argsort(-weights)[:4];J[v]=jj;W[v]=weights[jj]/weights[jj].sum()
    P[ids]=point;N[ids]=normal/np.linalg.norm(normal,axis=1)[:,None]
    for k,v in zip(('POSITION','NORMAL','JOINTS_0','WEIGHTS_0'),(P,N,J,W)):g.put(at[k],v)
    g.save(dst)
if __name__=='__main__':tailor(*sys.argv[1:])
