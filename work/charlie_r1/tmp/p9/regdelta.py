# tmp/p9/regdelta.py TAG OUT.npy box=x0,x1,y0,y1,z0,z1 (Godot m) [it=10] [lam=.5] [mu=-.53] [fade=.006] [mats=0] [normal=1]
# Taubin delta for Body verts in a Godot-space box (fade outside), from build/TAG_base.npz (v810 Body indexing) -> apply with tmp/p9h/bl_delta.py
import sys,numpy as np
tag,out=sys.argv[1:3];o=dict(x.split('=') for x in sys.argv[3:]);g=lambda k,v:float(o.get(k,v))
d=np.load(f'build/{tag}_base.npz');V=d['Body/V'].astype(float);T=d['Body/tri'];TM=d['Body/tri_mat'];nv=len(V)
mats=[int(m) for m in o.get('mats','0').split(',')];ok=np.zeros(nv,bool);ok[np.unique(T[np.isin(TM,mats)])]=True
bx=[float(v) for v in o['box'].split(',')];dist=np.zeros(nv)
for i in range(3): dist=np.maximum(dist,np.maximum(bx[2*i]-V[:,i],V[:,i]-bx[2*i+1]).clip(0))
w=np.clip(1-dist/g('fade',.006),0,1)*ok
Tm=T[np.isin(TM,mats)];E=np.r_[Tm[:,[0,1]],Tm[:,[1,2]],Tm[:,[2,0]]];E=np.unique(np.sort(E,1),axis=0)
deg=np.bincount(E.ravel(),minlength=nv).astype(float)
Q=V.copy()
for it in range(int(g('it',10))):
    for f in (g('lam',.5),g('mu',-.53)):
        S=np.zeros_like(Q);np.add.at(S,E[:,0],Q[E[:,1]]);np.add.at(S,E[:,1],Q[E[:,0]])
        L=S/np.maximum(deg,1)[:,None]-Q
        if o.get('normal','1')=='1':   # normal-only: no tangential sliding (texture stays put)
            fn=np.cross(Q[Tm[:,1]]-Q[Tm[:,0]],Q[Tm[:,2]]-Q[Tm[:,0]]);N=np.zeros_like(Q)
            for k in range(3): np.add.at(N,Tm[:,k],fn)
            N/=np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None];L=(L*N).sum(1)[:,None]*N
        Q=Q+f*L*w[:,None]
D=Q-V;print('REGDELTA verts',int((w>0).sum()),'max mm',round(float(np.linalg.norm(D,axis=1).max()*1000),2));np.save(out,D.astype('float32'))
