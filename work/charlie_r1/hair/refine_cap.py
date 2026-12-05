"""Projective outline fit on Rodin's cap. Solve regularised local metric offsets against Charlie's fixed cameras."""
from score import *
from scipy.spatial import cKDTree
from scipy.linalg import lstsq
N=420
def basis(v,centres):
    delta=(v[:,None]-centres)/[.072,.085,.053]
    b=np.exp(-.5*(delta**2).sum(2));return b/np.maximum(b.sum(1,keepdims=True),1e-10)
def apply_field(v,d):
    return basis(v,d['centres'])@d['delta']
def sample_boundary(mask):
    boundary=mask^ndimage.binary_erosion(mask);yy,xx=np.nonzero(boundary);return np.stack((xx,yy),1)
def fit():
    v,t,uv,im=load('cap');s=json.load(open(W.parent/'build/c44_shots.json'));s=[p for p in s if p['name'] not in ('zz_settle','head_front_blink')]
    weights={'head_front':3.,'head_q34_l':2,'head_q34_r':2,'head_profile_l':.85,'head_profile_r':.85,'head_q34_high':.65,'head_q34_low':.65,'head_high_front':.7}
    offs=np.array([0,0,0.]);center=v.mean(0)
    cs=[center+[.085*np.sin(a),-.095*np.cos(a),h] for a in np.linspace(0,2*np.pi,8,endpoint=False) for h in [-.032,.032]]
    cs=np.array(cs+[center+[0,0,.053]]);B=basis(v,cs);delta=np.zeros_like(cs)
    static=[]
    for c in s:
        a,mask,cap=reference(c['name']);cap=cv2.resize(cap.astype('uint8'),(N,N),interpolation=cv2.INTER_NEAREST).astype(bool)
        edges=sample_boundary(cap);kdt=cKDTree(edges);pp=project(c,game(np.eye(3)))-project(c,game(np.zeros((3,3))));pp=pp[:,:2]*N/1024
        static.append((edges,kdt,pp))
    for it in range(9):
        eq=[];rg=[];cur=v+B@delta;all_iou=[]
        for c,(refedge,kdt,pr) in zip(s,static):
            p=project(c,game(cur));p[:,:2]*=N/1024
            depth,idx,wb=render(p,t,N,N);edge=sample_boundary(idx>=0);xy=edge[::2]
            diff=refedge[kdt.query(xy)[1]]-xy
            invxy=refedge[::2];ab=edge[cKDTree(edge).query(invxy)[1]];xy=np.concatenate([xy,ab]);diff=np.concatenate([diff,invxy-ab])
            bi=idx[xy[:,1],xy[:,0]];bw=wb[xy[:,1],xy[:,0]];bw=np.c_[1-bw.sum(1),bw];bs=(B[t[bi]]*bw[:,:,None]).sum(1)
            A=np.einsum('nk,dt->ntkd',bs,pr).reshape(-1,len(cs)*3)
            w=weights[c['name']]**.5*np.repeat(np.minimum(1,10/np.maximum(np.linalg.norm(diff,axis=1),1))**.5,2)
            eq.append(A*w[:,None]);rg.append(diff.flatten()*w)
        # Penalise deviation from the reference mesh and discontinuity between neighbouring controls.
        n=len(cs);dist=np.linalg.norm(cs[:,None]-cs[None],axis=2);i,j=np.nonzero((dist<.099)&(np.arange(n)[:,None]<np.arange(n)))
        reg=np.zeros((len(i),n));reg[np.arange(len(i)),i]=1;reg[np.arange(len(j)),j]=-1
        reg=np.kron(reg,np.eye(3))*105.;eq.extend([reg,np.eye(3*n)*95]);rg.extend([-reg@delta.flatten(),-95*delta.flatten()])
        step=lstsq(np.vstack(eq),np.concatenate(rg),lapack_driver='gelsy')[0].reshape(-1,3)
        delta+=step*.72
    print('cap max surface shift mm',np.linalg.norm(B@delta,axis=1).max()*1000)
    np.savez(W/'refinement/cap_field.npz',centres=cs,delta=delta)
    for name in ['cap','fringe']:
        path=W/f'{name}.npz';d=np.load(path);p=d['v'];c=apply_field(p,dict(centres=cs,delta=delta))
        if name=='fringe':
            a=np.arctan2(p[:,0],-(p[:,1]-.015));h=np.interp(abs(a),np.deg2rad([0,60,90,135,180]),[1.564,1.545,1.528,1.513,1.505])
            w=np.clip((p[:,2]-h+.03)/.033,0,1)
            c*=w[:,None]
        np.savez_compressed(W/'refinement'/path.name,v=p+c,tri=d['tri'],uv=d['uv'])
if __name__=='__main__':fit()
