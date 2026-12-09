"""Smooth the geometric fold at the old armhole (welded Taubin in a band), recompute normals there.
usage: crease.py SRC DST [iters] [band_mm] [maxdisp_mm]  (operates on rest positions; weights unchanged)"""
import sys,json,numpy as np,trimesh
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix,diags
from shirtparts import *
import seam3
def main(src,dst,iters=10,band=12,maxd=3,Df=40,Dt=6,Db=15):
    g,P0,F,L=load(src);pr=primitive(g,'MaxShirt');at=pr['attributes']
    isS=np.isin(L,SLEEVE);isB=np.isin(L,BODY)
    # weld coincident vertices (positions identical to 1e-6) for adjacency
    key=np.round(P0/1e-6).astype(np.int64);_,wid,winv=np.unique(key,axis=0,return_index=True,return_inverse=True)
    winv=winv.ravel();nW=winv.max()+1;FW=winv[F]
    E=np.sort(FW[:,[0,1,1,2,2,0]].reshape(-1,2),1);E=np.unique(E,axis=0);E=E[E[:,0]!=E[:,1]]
    A=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(nW,nW)).tocsr()
    deg=np.asarray(A.sum(1)).ravel();Lap=diags(1/np.maximum(deg,1))@A
    W=P0[wid].astype(float)
    # seam welded verts = those shared by sleeve and body vertices, where the seam moved
    sv=np.zeros(nW,bool);bv=np.zeros(nW,bool);sv[winv[isS]]=True;bv[winv[isB]]=True;seamW=sv&bv
    Pp=posed(src,P0);c={s:Pp[seamW[winv]&(np.sign(Pp[:,0])==s)].mean(0) for s in (1,-1)}
    seamidx=np.flatnonzero(seamW);Dm=np.zeros(len(seamidx))
    for i,w in enumerate(seamidx):
        v=np.flatnonzero(winv==w)[0];Dm[i]=seam3.Dfun(Pp[v:v+1],c[int(np.sign(Pp[v,0]))],Df,Dt,Db)[0]
    act=seamidx[Dm>.004]
    d=cKDTree(W[act]).query(W)[0];wgt=np.clip(1-d/(band/1000),0,1)**1.5
    wgt[~(sv|bv)]=0  # only shirt body/sleeve panels
    # don't touch the collar region or hem: shirt comps other than body/sleeve are excluded via sv|bv
    X=W.copy()
    for it in range(int(iters)):
        for lam in (.5,-.53):
            X=X+lam*wgt[:,None]*(Lap@X-X)
    disp=X-W;l=np.linalg.norm(disp,axis=1);s=np.minimum(1,(maxd/1000)/np.maximum(l,1e-12));X=W+disp*s[:,None]
    Pn=X[winv].astype(np.float32);moved=np.linalg.norm(Pn-P0,axis=1)
    m=trimesh.Trimesh(X,FW,process=False);Nw=m.vertex_normals
    N=g.get(at['NORMAL']).copy();ch=wgt[winv]>0;N[ch]=Nw[winv[ch]]
    g.put(at['POSITION'],Pn);g.put(at['NORMAL'],N.astype(np.float32))
    # POSITION accessor bounds
    acc=g.J['accessors'][at['POSITION']];acc['min']=Pn.min(0).tolist();acc['max']=Pn.max(0).tolist()
    g.save(dst);print('moved verts',int((moved>1e-5).sum()),'max mm',round(float(moved.max()*1000),2),'normals reset',int(ch.sum()))
if __name__=='__main__':
    a=sys.argv[1:];main(a[0],a[1],*[float(x) for x in a[2:]])
