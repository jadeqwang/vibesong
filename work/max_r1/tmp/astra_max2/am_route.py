"""Seat the upper strap on the known collar-clear route, joined to the new settled lower strap."""
import sys,json
import numpy as np
import trimesh
from scipy.ndimage import maximum_filter1d,gaussian_filter1d
from scipy.spatial import cKDTree
from ag_strap import fitted
from xmg_rig import Rig
from xmg_strap import torso

def seated(model,pose_file,chain_file,out):
    ref=np.load('../astra_guitar/build/ag14_strap.npz')
    r=Rig(model);d=json.load(open(pose_file));m=torso(r,d['pose'])
    new=fitted(np.load(chain_file),m,'MaxCollar' in r.M)
    # The lower webbing and both guitar buttons follow the new Rapier solve.
    # Preserve the approved, smoothly supported route over the collar. Ease the
    # junction over a hand-width of the chest and upper back.
    for points,normals in [('V','N'),('BV','BN'),('X',None)]:
        before=ref[points];after=np.array(new[points]);assert len(before)==len(after)
        w=np.clip((after[:,1]-1.095)/.145,0,1);w=w*w*(3-2*w);w=w[:,None]
        new[points]=after*(1-w)+before*w
        if normals:
            n=np.array(new[normals])*(1-w)+ref[normals]*w
            new[normals]=n/np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-8)
    # Check the full width against the shirt along an outward ray. Apply one
    # smooth lift per cross-section so the inner edge cannot fold onto a collar.
    shirt=r.M['MaxShirt']
    mesh=trimesh.Trimesh(r.skin('MaxShirt',d['pose']),shirt['F'],process=False)
    X=np.asarray(new['X']);V=np.asarray(new['V']);count=len(X)
    indices=np.arange(len(V))%count
    normal=np.c_[np.zeros(count),np.maximum((X[:,1]-1.251)*1.33,0),X[:,2]+.035]
    normal/=np.maximum(np.linalg.norm(normal,axis=1)[:,None],1e-8)
    use=np.flatnonzero((V[:,1]>1.10)&(V[:,0]>.015))
    ray=normal[indices[use]]
    hit,ii,_=mesh.ray.intersects_location(V[use]+.070*ray,-ray,multiple_hits=False)
    amount=((hit-V[use[ii]])*ray[ii]).sum(1)+.0026
    valid=(amount>0)&(amount<.035)
    need=np.zeros(count);np.maximum.at(need,indices[use[ii[valid]]],amount[valid])
    smooth=gaussian_filter1d(maximum_filter1d(need,5),1.15)
    lift=np.maximum(need,smooth)[:,None]*normal
    near=cKDTree(X).query(new['BV'])[1]
    new['BV']+=lift[near];new['V']+=lift[indices];new['X']+=lift
    # Keep the inner front edge on the chest side of the folded leaf.
    # Carry this shallow lateral ease across the entire width of the ribbon.
    f=np.exp(-((X[:,1]-1.263)/.045)**2)*np.clip((X[:,2]-.008)/.032,0,1)
    correction=.008*f
    new['V'][:,0]+=correction[indices];new['BV'][:,0]+=correction[near];new['X'][:,0]+=correction
    new['length']=np.linalg.norm(np.diff(new['X'],axis=0),axis=1).sum()
    np.savez(out,**new)
if __name__=='__main__':seated(*sys.argv[1:])
