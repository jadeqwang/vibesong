"""Close the measured depth step inside the anterior pinna while pinning the exterior helix."""
from pathlib import Path
import sys,json,numpy as np
from scipy.spatial.distance import cdist
from scipy.sparse.csgraph import dijkstra
from scipy.sparse import coo_matrix
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'hair'))
from score import project,render
d=np.load(root/'build/ast801_base.npz');V=d['Body/V'];T=d['Body/tri'];mat=d['Body/tri_mat'];ear=d['Body/w_ears']>.1
state={};output=np.zeros_like(V)
for s,sign in zip(json.load(open(root/'build/ast801_shots.json'))[1:3],[1,-1]):
    name=s['name'];sel=np.flatnonzero(ear&(V[:,0]*sign>0));c0=V[sel]
    centres=c0[::3];sig=.0045
    R=np.exp(-.5*cdist(c0,centres,'sqeuclidean')/sig**2)
    B=np.zeros((len(V),len(centres)));B[sel]=R
    J=project(s,np.eye(3))-project(s,np.zeros((3,3)));view=J[:,2];right=J[:,0]*s['ortho']/1024
    def picks(v):
        q=project(s,v);uv=q[T,:2];a=uv[:,1]-uv[:,0];b=uv[:,2]-uv[:,0]
        front=np.flatnonzero(a[:,0]*b[:,1]-a[:,1]*b[:,0]<0)
        depth,ii,ws=render(q,T[front]);tri=front[ii]
        pairs=[];jump=[]
        for y in range(402,485):
            line=depth[y];lo,hi=(650,708) if sign==1 else (330,395)
            i=np.arange(lo,hi);j=i+1
            mask=(mat[tri[y,i]]==5)&(mat[tri[y,j]]==5)
            dx=np.nan_to_num(line[i]-line[j],nan=0.,posinf=0.,neginf=0.)*sign
            dx[~mask]=0
            if dx.max()<.0025 or dx.max()>.018:continue
            k=i[np.argmax(dx)];near,far=(k,k+1) if sign==1 else (k+1,k)
            def feat(x):
                w=ws[y,x];return np.r_[1-w.sum(),w]@B[T[tri[y,x]]]
            pairs.append((feat(near),feat(far)));jump.append(dx.max())
        return np.array(pairs),np.array(jump)
    pair,jump=picks(V)
    # Compress the step along the observation ray. Move its forward lip a little towards the tragus.
    A=np.vstack((pair[:,0],pair[:,1],R*.35,np.eye(len(centres))*1.1))
    target=np.r_[-(jump-.0018)*.62,(jump-.0018)*.32,np.zeros(len(sel)+len(centres))]
    c=np.linalg.lstsq(A,target,rcond=1e-5)[0]
    frontmove=np.linalg.lstsq(A,np.r_[np.minimum(jump*.43,.0036),np.zeros(len(jump)+len(sel)+len(centres))],rcond=1e-5)[0]
    output[sel]=(R@c)[:,None]*view-(R@frontmove)[:,None]*sign*right
    _,new=picks(V+output);state[name]={'rays_before':len(jump),'rays_after':len(new),'mean_step_before_mm':float(jump.mean()*1000),'mean_step_after_mm':float(new.mean()*1000),'max_before_mm':float(jump.max()*1000),'max_after_mm':float(new.max()*1000)}
print(state);np.save(root/'finish/ear_wall.npy',output);(root/'finish/ear_steps.json').write_text(json.dumps(state,indent=1))
