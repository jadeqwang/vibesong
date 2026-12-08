import sys,numpy as np, trimesh
S=np.load(sys.argv[1],allow_pickle=True); X=S['X']; cb,nR,K,nb=S['collar_grid']; CV=X[cb:cb+nR*K].reshape(nR,K,3)
I=np.load('merge/xmm_shirt_in.npz',allow_pickle=True); sm=trimesh.Trimesh(I['X'],np.array([f for f in I['SF']]),process=False)
for k in [0,4,8,12,24]:
    col=CV[:,k]; cp,d,_=trimesh.proximity.closest_point(sm,col)
    print(k,'row0',col[0].round(3),'tip',col[-1].round(3),'d_shirt mm row0/root/-3/tip',(d[[0,nb,-3,-1]]*1000).round(1))
