"""Restore conchal relief from the original, indexed male MakeHuman ear. Keep root, helix and lobe attached."""
from probe import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
ear=d['Body/w_ears']>.1
src=np.load(root/'d/wrap_wrap.npz')['P0'][:,[0,2,1]].copy();src[:,2]*=-1
T=d['Body/tri']
edges=np.unique(np.sort(T[:,[0,1,1,2,2,0]].reshape(-1,2),axis=1),axis=0)
g=coo_matrix((np.ones(len(edges)),edges.T),shape=(len(v),len(v))).tocsr()
boundary=np.unique(edges[ear[edges[:,0]]!=ear[edges[:,1]]]);dd=dijkstra(g,directed=False,indices=boundary,min_only=True)
delta=np.zeros_like(v)
for sign in [1,-1]:
    sel=ear&(v[:,0]*sign>0)
    p=src[sel];q=v[sel]
    # Similarity transform matches the attachment and outer rim without inheriting the wrap's compression.
    wp=(1+2*(dd[sel]<3)).astype(float);wp/=wp.sum()
    a=p-(wp[:,None]*p).sum(0);b=q-(wp[:,None]*q).sum(0)
    u,sv,vh=np.linalg.svd(a.T@(wp[:,None]*b));R=u@vh
    aligned=(sv.sum()/(a*a*wp[:,None]).sum())*a@R+(wp[:,None]*q).sum(0)
    disp=aligned-q
    # The anterior ear wall lacks the taper into the cheek. Recess the front wall locally.
    h=(q[:,1]-q[:,1].min())/np.ptp(q[:,1]);z=(q[:,2]-q[:,2].mean())/.012
    dip=np.exp(-.5*((h-.48)/.24)**2-.5*((z-.25)/.45)**2)
    disp[:,0]-=sign*.0035*dip
    w=np.clip(dd[sel]/4,0,1)*np.clip((h+.03)/.22,0,1)*np.clip((1.13-h)/.25,0,1)
    delta[sel]=disp*.8*w[:,None]
    print(sign,'n',sel.sum(),'RMS/max mm',np.round([np.sqrt(np.mean(np.sum(delta[sel]**2,1))),np.linalg.norm(delta[sel],axis=1).max()],5)*1000)
np.save(root/'profile/ear_delta.npy',delta)
