"""Two-sided frozen-camera contour fit. Smooth displacements are carried by all facial targets."""
from probe import *
from scipy.spatial.distance import cdist
from scipy.ndimage import gaussian_filter1d
centres=np.array([(y,z) for y in np.arange(1.315,1.416,.018) for z in np.arange(0,.126,.020)])
def smooth(t):
    t=np.clip(t,0,1);return t*t*(3-2*t)
gate=(smooth((.088-abs(v[:,0]))/.055)*smooth((1.418-v[:,1])/.010)*smooth((v[:,1]-1.265)/.045)*smooth((v[:,2]+.014)/.024))
basis=np.exp(-.5*cdist(v[:,1:]/[.017,.020],centres/[.017,.020],'sqeuclidean'))*gate[:,None]
def jac(s):return (project(s,np.eye(3))-project(s,np.zeros((3,3))))[1:,:2]
def eq(q,jacobian,n):
    # q is the barycentric blend of the radial basis values at each visible triangle point.
    jj=n@jacobian.T
    return np.hstack([q*jj[:,i:i+1] for i in (0,1)])
def qb(points,idx,b):
    x,y=points.T
    bc=b[y,x]
    return (basis[tri[idx[y,x]]]*np.c_[1-bc.sum(1),bc][:,:,None]).sum(1)
def prim():
    MAT=[]
    for s in shots[:3]:
        _,idx,b=render(project(s,v),tri);m=(idx>=0).astype(np.uint8)
        # Front and three-quarter chin outline in an isolated facial mask, separate from the throat.
        tv=v[tri].mean(1);facetri=tri[(tv[:,1]>1.368)&(tv[:,2]>.041)]
        _,fi,_=render(project(s,v),facetri);cont=cv2.findContours((fi>=0).astype('uint8'),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0]
        pts=max(cont,key=len)[:,0,:];x,y=pts.T;sel=(y>585)&(y<730)&(idx[y,x]>=0);pts=pts[sel][::2]
        q=qb(pts,idx,b);j=jac(s)
        for n in np.eye(2):MAT.append(eq(q,j,np.tile(n,(len(q),1)))*.60)
    return np.vstack(MAT)
P=prim();c=np.zeros((2,len(centres)));V=v.copy()
diagnostic('baseline',V)
for it in range(7):
    mat=[];rhs=[]
    for s in shots[3:5]:
        r,m,idx,b,_=curves(s,V);q=qb(m,idx,b)
        sm=gaussian_filter1d(r.astype(float),2,axis=0,mode='nearest')
        tg=np.gradient(sm,axis=0);nn=np.column_stack((-tg[:,1],tg[:,0]));nn/=np.maximum(1e-8,np.linalg.norm(nn,axis=1))[:,None]
        for inv in [False,True]:
            if inv:a=cKDTree(m).query(r)[1];k=np.arange(len(r))
            else:a=np.arange(len(m));k=cKDTree(r).query(m)[1]
            n=nn[k];mat.append(eq(q[a],jac(s),n));rhs.append(((r[k]-m[a])*n).sum(1))
    M=np.vstack(mat);t=np.concatenate(rhs)
    # Fit increments in millimetres, penalizing final roughness and movement on protected faces.
    reg=np.eye(M.shape[1])*2.8
    M=np.vstack([M*.001,P*.001,reg])
    t=np.r_[t,-P@c.ravel(),-reg@c.ravel()*1000]
    step=np.linalg.lstsq(M,t,rcond=1e-5)[0].reshape(c.shape)*.001
    c+=.78*step
    D=np.zeros_like(v);D[:,1:]=basis@c.T;V=v+D
    print(it,'max mm',np.linalg.norm(D,axis=1).max()*1000)
np.save(root/'profile/jaw_delta.npy',D)
diagnostic('jaw',V)
