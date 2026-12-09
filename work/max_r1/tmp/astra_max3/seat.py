"""Clear the back of the new shirt using the smallest smooth lift of each strap cross-section."""
import json,sys
from pathlib import Path
import numpy as np
import trimesh
from scipy.ndimage import maximum_filter1d,gaussian_filter1d
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
from xmg_rig import Rig
from ab_build import primitive

def seat(src,dst,strap):
    pose=json.loads(Path('../astra_max2/build/am49_pose.json').read_text())['pose']
    r=Rig(src,meshes=['MaxShirt','GuitarStrap']);g=r.g
    garment=trimesh.Trimesh(r.skin('MaxShirt',pose),r.M['MaxShirt']['F'],process=False)
    with np.load('../astra_max2/build/am32_strap.npz') as archive:
        s={k:archive[k] for k in archive.files}
    V=s['V'];X=s['X'];cross=np.arange(len(V))%len(X)
    normal=np.c_[np.zeros(len(X)),np.maximum((X[:,1]-1.251)*1.33,0),X[:,2]+.035]
    normal/=np.maximum(np.linalg.norm(normal,axis=1)[:,None],1e-12)
    use=np.flatnonzero((V[:,0]>.065)&(V[:,1]>1.23)&(V[:,2]<-.050))
    ray=normal[cross[use]];hit,i,_=garment.ray.intersects_location(V[use]+.05*ray,-ray,multiple_hits=False)
    gap=np.einsum('ij,ij->i',hit-V[use[i]],ray[i])+.002
    needed=np.zeros(len(X));ok=(gap>0)&(gap<.02)
    np.maximum.at(needed,cross[use[i[ok]]],gap[ok])
    lift=np.maximum(needed,gaussian_filter1d(maximum_filter1d(needed,5),1.1))
    shift=lift[:,None]*normal
    # Transport the woven normal with the change of the local longitudinal tangent.
    before=np.gradient(X,axis=0);after=np.gradient(X+shift,axis=0)
    before/=np.linalg.norm(before,axis=1)[:,None];after/=np.linalg.norm(after,axis=1)[:,None]
    axis=np.cross(before,after);length=np.linalg.norm(axis,axis=1);a=np.arctan2(length,(before*after).sum(1))
    rot=Rotation.from_rotvec(axis*(a/np.maximum(length,1e-12))[:,None])
    m=r.M['GuitarStrap'];world=r.skin('GuitarStrap',pose)
    distance,id=cKDTree(V).query(world);assert distance.max()<1e-6
    j=cross[id];A=(r.mats(pose)[m['J']]*m['W'][:,:,None,None]).sum(1)[:,:3,:3]
    att=primitive(g,'GuitarStrap')['attributes'];P=g.get(att['POSITION']);N=g.get(att['NORMAL']);active=lift[j]>1e-9
    P[active]+=np.linalg.solve(A[active],shift[j[active],:,None])[:,:,0]
    norm=np.einsum('nij,nj->ni',A,N);norm=rot[j].apply(norm)
    N[active]=np.linalg.solve(A[active],norm[active,:,None])[:,:,0];N[active]/=np.linalg.norm(N[active],axis=1)[:,None]
    g.put(att['POSITION'],P);g.put(att['NORMAL'],N);g.save(dst)
    s['V']=V+shift[cross];s['X']=X+shift;s['N']=rot[cross].apply(s['N']);s['length']=np.linalg.norm(np.diff(s['X'],axis=0),axis=1).sum()
    # Replace a previous local symlink atomically, preserving the source archive.
    tmp=Path('tmp/seat_output.npz');np.savez(tmp,**s);tmp.replace(strap)
    Path('audit/am59_strap_lift.json').write_text(json.dumps(dict(max_lift_mm=float(lift.max()*1000),cross_sections_over_one_tenth_mm=int((lift>.0001).sum()),cross_sections=len(X)),indent=1))
if __name__=='__main__':seat(*sys.argv[1:])
