"""Fit just the submental line, neck sides and lobule on the fitted release mesh with fixed cameras."""
from pathlib import Path
import sys,json
import numpy as np,cv2
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
from scipy.spatial.distance import cdist
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'profile'))
import probe as p
dense=(len(sys.argv)>1 and sys.argv[1]=='dense')
tag='ast804' if dense else 'o797'
d=np.load(root/f'build/{tag}_base.npz');V0=d['Body/V'];T=d['Body/tri']
mid=V0[T].mean(1);Ts=T[(abs(mid[:,0])<.107)&(mid[:,1]>1.235)]
def ramp(t):t=np.clip(t,0,1);return t*t*(3-2*t)
x,y,z=V0.T;ear=d['Body/w_ears']>.1
# Distinct supports preserve the mouth, eye and nose keys and the neck attachment to the shirt.
jawgate=ramp((1.404-y)/.014)*ramp((y-1.294)/.032)*ramp((z+.034)/.035)*ramp((.095-abs(x))/.023)
eargate=ramp((1.477-y)/.022)*ramp((y-1.423)/.018)*ramp((abs(x)-.055)/.020)*ramp((.03-z)/.02)
def basis(g,spacing,count):
    ids=np.flatnonzero(g>.04);pos=V0[ids]/spacing
    centres=[np.argmax(pos[:,1])];dst=np.full(len(ids),np.inf)
    for i in range(count-1):
        dst=np.minimum(dst,np.linalg.norm(pos-pos[centres[-1]],axis=1))
        centres.append(np.argmax(dst))
    return np.exp(-.5*cdist(V0/spacing,pos[centres],'sqeuclidean'))*g[:,None]
B=np.column_stack((basis(jawgate,[.027,.019,.023],70),basis(eargate,[.013,.010,.014],25)))
if dense:
    narrow=jawgate*ramp((z-.019)/.015)*ramp((.104-z)/.012)*ramp((1.393-y)/.010)
    B=basis(narrow,[.022,.012,.013],64)
shots=p.shots;J=lambda s:(p.project(s,np.eye(3))-p.project(s,np.zeros((3,3))))[:,:2]
def baryfeat(t,q,w):return (B[t]*np.c_[1-w.sum(1),w][:,:,None]).sum(1)
def eq(b,j,n):
    g=n@j.T
    return np.hstack([b*g[:,i,None]*.001 for i in range(3)])
ref=[np.load(root/f'metric/ref/{s["name"]}_masks.npz')['face'] for s in shots[:8]]
profile_targets={}
for s in shots[3:5]:
    name=s['name'];im=cv2.imread(str(p.ref/(name+'.png'))).astype('int16')
    m=(im[:,:,2]-im[:,:,0]>18)|(im.max(2)<138)
    profile_targets[name]=p.contour(m,s)
def distrow(s,V):
    _,ii,b=p.render(p.project(s,V),Ts)
    r=profile_targets[s['name']];m=p.contour(ii>=0,s)
    normals=gaussian_filter1d(r.astype(float),2,axis=0,mode='nearest')
    norm=np.gradient(normals,axis=0);norm=norm[:,::-1]*[-1,1];norm/=np.maximum(1e-8,np.linalg.norm(norm,axis=1))[:,None]
    q=baryfeat(Ts[ii[m[:,1],m[:,0]]],m,b[m[:,1],m[:,0]])
    a=np.r_[np.arange(len(m)),cKDTree(m).query(r)[1]];k=np.r_[cKDTree(r).query(m)[1],np.arange(len(r))]
    n=norm[k];wt=(2.7 if dense else 1.05)*ramp((m[a,1]-585)/24)*ramp((750-m[a,1])/12)
    return eq(q[a],J(s),n)*wt[:,None],((r[k]-m[a])*n).sum(1)*wt
def edge(a,r,side):
    return np.argmax(a[r],1) if side<0 else 1023-np.argmax(a[r,::-1],1)
def outer(s,V,i):
    _,ii,b=p.render(p.project(s,V),T);mask=ii>=0
    rf=ref[i];r=np.flatnonzero(np.load(root/f'tmp/o6/dband_{s["name"]}.npy').any(1))[::2]
    M=[];rhs=[]
    for side in [-1,1]:
        a=edge(mask,r,side);t=edge(rf,r,side);vid=T[ii[r,a]]
        q=baryfeat(vid,a,b[r,a])
        pos=V[vid].mean(1)
        good=(abs(t-a)<19)&(q.max(1)>.025)
        ep=ear[vid].any(1)
        # Ears stop where the drawing has a visible helix/lobule; sideburns never drive skin.
        neck=pos[:,1]<1.390;lob=ep&(pos[:,1]<1.474)
        w=np.where(neck|lob,1.4,.25)*good*(1.6 if i in (0,1,2) else .4)
        M.append(eq(q,J(s),np.tile([1.,0],(len(r),1)))*w[:,None]);rhs.append((t-a)*w)
    return np.vstack(M),np.concatenate(rhs)
V=V0.copy();C=np.zeros(3*B.shape[1]);e=[]
for it in range(6):
    rows=[distrow(s,V) for s in shots[3:5]]+[outer(shots[i],V,i) for i in (0,1,2,5,6)]
    M=np.vstack([m for m,t in rows]);t=np.concatenate([t for m,t in rows])
    # Strong priors prevent either profile drawing from taking the larynx or ears off-axis.
    reg=np.vstack([np.eye(len(C))*4.2,np.kron(np.eye(3),B[(B.max(1)>.015)][::2])*1.6])
    step=np.linalg.lstsq(np.vstack([M,reg]),np.r_[t,-reg@C],rcond=1e-5)[0]
    C+=.65*step;D=.001*B@C.reshape(3,-1).T
    norm=np.linalg.norm(D,axis=1)
    D*=np.minimum(1,.004/np.maximum(norm,1e-12))[:,None]
    V=V0+D;print(it,'max mm',round(np.linalg.norm(D,axis=1).max()*1000,1))
np.save(root/('finish/curve.npy' if dense else 'finish/contour.npy'),D)
p.tri=Ts;p.diagnostic('finish_curve' if dense else 'finish_fit',V)
for s in shots[:3]:
    n=s['name'];band=np.load(root/f'tmp/o6/dband_{n}.npy');a=np.load(root/f'tmp/o6/dface_{n}.npy')&band
    for label,vv in [('old',V0),('new',V)]:
        _,ii,_=p.render(p.project(s,vv),T);m=(ii>=0)&band;print(n,label,(a&m).sum()/(a|m).sum())
