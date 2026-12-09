"""Fit one posed-space field across the cut from body and sleeve anchors."""
import sys,os,json,cv2,numpy as np,trimesh
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter,distance_transform_edt
from shirtparts import *
from seam import demod
from sleeve_cut import coordinates
from ab_build import ramp
def poisson(Xv,ys,xs,inb,d,ni,qpart,ext,G,S,n,Nt,outer,oldph,origpart):
    import scipy.sparse as sp
    from scipy.sparse.linalg import lsqr
    # smoothed gradient along the armhole (15 mm), per part
    ts=cKDTree(S);Gs=np.zeros_like(G)
    for i in range(len(S)):
        j=np.array(ts.query_ball_point(S[i],GSMOOTH));j=j[qpart[j]==qpart[i]];Gs[i]=G[j].mean(0)
    idx=np.flatnonzero(inb);part=qpart[ni[idx]];phi=np.zeros(len(idx))
    grid=-np.ones((n,n),int);grid[ys[idx],xs[idx]]=np.arange(len(idx))
    X=Xv[idx];Gt=Gs[ni[idx]].copy()
    if FALL and Nt is not None:
        nz=part%10==0;nn=Nt[idx][nz];nn/=np.maximum(np.linalg.norm(nn,axis=1),1e-9)[:,None]
        th=np.cross(np.array([0.,1.,0.]),nn);th/=np.maximum(np.linalg.norm(th,axis=1),1e-9)[:,None]
        mag=np.linalg.norm(Gt[nz],axis=1);sg=np.sign((th*Gt[nz]).sum(1));sg[sg==0]=1
        Gt[nz]=th*(sg*mag)[:,None]
    elif VERT:
        # vertical stripes: no phase change along world-up, keep frequency (not for the yoke part)
        nz=part%10==0;mag=np.linalg.norm(Gt[nz],axis=1);Gt[nz,1]=0
        Gt[nz]*= (mag/np.maximum(np.linalg.norm(Gt[nz],axis=1),1e-9))[:,None]
    pairs=[]
    for dy,dx in ((0,1),(1,0)):
        a=grid[:n-dy,:n-dx];b=grid[dy:,dx:];m=(a>=0)&(b>=0);pairs.append(np.c_[a[m],b[m]])
    # 3D coupling across the sleeve's own internal seams (texels close in 3D but far in texture)
    tk=cKDTree(X);cp=np.array(sorted(tk.query_pairs(.0012)),int).reshape(-1,2)
    far=np.hypot(ys[idx][cp[:,0]]-ys[idx][cp[:,1]],xs[idx][cp[:,0]]-xs[idx][cp[:,1]])>3;pairs.append(cp[far])
    pr=np.vstack(pairs);pr=pr[part[pr[:,0]]==part[pr[:,1]]]
    rhs=((Gt[pr[:,0]]+Gt[pr[:,1]])/2*(X[pr[:,1]]-X[pr[:,0]])).sum(1)
    rows=np.arange(len(pr));A=sp.coo_matrix((np.r_[-np.ones(len(pr)),np.ones(len(pr))],(np.r_[rows,rows],np.r_[pr[:,0],pr[:,1]])),shape=(len(pr),len(idx)))
    # Dirichlet: texels within 1.5 mm of the old armhole take the body's measured phase
    bc=np.flatnonzero(d[idx]<.0015);w=10.
    B=sp.coo_matrix((np.full(len(bc),w),(np.arange(len(bc)),bc)),shape=(len(bc),len(idx)))
    bval=ext(X[bc],ni[idx][bc])*w
    # weak prior toward the local extension everywhere (keeps islands without a boundary anchored)
    w2=.02;C=sp.identity(len(idx))*w2;cval=ext(X,ni[idx])*w2
    # Fix the far edge to the measured sleeve phase, with an integer gauge
    # and phase sign chosen once per original sleeve island.
    edge=np.flatnonzero(outer[idx]&np.isfinite(oldph[idx]))
    phi1=oldph[idx][edge].copy();pred=ext(X[edge],ni[idx][edge])
    for k in np.unique(origpart[idx][edge]):
        use=origpart[idx][edge]==k
        direct=phi1[use]-pred[use];inverse=-phi1[use]-pred[use]
        if np.std(inverse)<np.std(direct):phi1[use]*=-1
        phi1[use]+=np.rint(np.median(pred[use]-phi1[use]))
    E=sp.coo_matrix((np.full(len(edge),w),(np.arange(len(edge)),edge)),shape=(len(edge),len(idx)))
    M=sp.vstack([A,B,C,E]).tocsr();r=np.r_[rhs,bval,cval,w*phi1]
    sol=lsqr(M,r,atol=1e-10,btol=1e-10,iter_lim=20000)[0]
    res=A@sol-rhs;print('rhs abs pct',np.percentile(abs(rhs),[50,99]).round(3),'res pct',np.percentile(abs(res),[50,90,99,100]).round(3))
    bres=B@sol/w-bval/w;print('bc res pct',np.percentile(abs(bres),[50,90,99]).round(3))
    # bc neighbour consistency
    bp=pr[np.isin(pr[:,0],bc)&np.isin(pr[:,1],bc)]
    vb=np.zeros(len(idx));vb[bc]=bval/w;print('bc neighbour jump pct',np.percentile(abs(vb[bp[:,0]]-vb[bp[:,1]]),[50,90,99,100]).round(3))
    print('poisson unknowns',len(idx),'pairs',len(pr),'cross-seam pairs',far.sum(),'bc',len(bc),'resid grad rms cyc',np.sqrt(np.mean((A@sol-rhs)**2)).round(4))
    return sol
VERT=os.environ.get('VERT','1')=='1';FALL=os.environ.get('FALL','1')=='1';GSMOOTH=float(os.environ.get('GSMOOTH',.03))
PADW=int(os.environ.get('PADW',24))
def main(src,dst,trial):
    g,P0,F,L=load(src);P=posed(src,P0);n=2048;im=image_ref(g,'MaxShirt');tex=read(g,im);out=tex.astype(float)
    E=np.sort(F[:,[0,1,1,2,2,0]].reshape(-1,2),1);u,c=np.unique(E,axis=0,return_counts=True);bnd=u[c==1]
    isS=np.isin(L,SLEEVE);isB=np.isin(L,BODY);bidx=np.flatnonzero(isB);tb=cKDTree(P[isB])
    dd,_=tb.query(P);sb=bnd[isS[bnd[:,0]]&isS[bnd[:,1]]];arm=sb[(dd[sb[:,0]]<.006)&(dd[sb[:,1]]<.006)]
    t=np.linspace(0,1,12)[:,None,None];S=(P[arm[:,0]][None]*(1-t)+P[arm[:,1]][None]*t).reshape(-1,3)
    S=np.unique(np.round(S,5),axis=0);ts=cKDTree(S)
    Nv=trimesh.Trimesh(P,F,process=False).vertex_normals;SN=Nv[bidx[tb.query(S)[1]]]
    # measured phase on body texels, yoke separate
    bodyX=[];bodyP=[];bodyPart=[];bodyC=[];Ms={};PH={}
    for k in BODY:
        X,M=texels(g,F,L,(k,),points=P);Ms[k]=M
        yoke=np.zeros_like(M)
        if k==0:
            a=tex.astype(float);ch=gaussian_filter(a[...,0]-a[...,2],1.5);gy,gx=np.gradient(ch)
            yoke=(gaussian_filter(gy*gy*M,8)>1.5*gaussian_filter(gx*gx*M,8))&M&(P0[:,1].max()>0)
            # restrict to the top back (yoke is above the back's horizontal seam)
            X0,_=texels(g,F,L,(0,));yoke&=(X0[...,1]>1.2)&(X0[...,2]<-.03)
            yoke=cv2.morphologyEx(yoke.astype(np.uint8),cv2.MORPH_OPEN,np.ones((9,9),np.uint8)).astype(bool)
        for part,sel in ((0,M&~yoke),(1,yoke)):
            if sel.sum()<500:continue
            ph,A,_=demod(tex,sel);m=sel&(A>np.percentile(A[sel],20));PH.setdefault(k,np.full(M.shape,np.nan))[sel]=ph[sel]
            bodyX.append(X[m]);bodyP.append(ph[m]);bodyPart.append(np.full(m.sum(),k*10+part));bodyC.append(tex[m])
    bodyX=np.vstack(bodyX);bodyP=np.concatenate(bodyP);bodyPart=np.concatenate(bodyPart);bodyC=np.vstack(bodyC).astype(float)
    tbx=cKDTree(bodyX)
    # palette phase->colour from body texels near the armhole (non-yoke)
    near=(ts.query(bodyX)[0]<.07)&(bodyPart%10==0);bins=((bodyP[near]%1)*64).astype(int)
    pal=np.array([np.median(bodyC[near][bins==j],0) for j in range(64)]);pal=np.vstack([pal,pal[:1]])
    lookup=lambda p:np.stack([np.interp((p%1)*64,np.arange(65),pal[:,i]) for i in range(3)],1)
    # local linear fit per armhole sample, on the part of the nearest body texel
    qpart=bodyPart[tbx.query(S)[1]];phi0=np.zeros(len(S));G=np.zeros((len(S),3));ok=np.zeros(len(S),bool);rms=np.zeros(len(S))
    for i,q in enumerate(S):
        for r in (.025,.04,.06):
            idx=np.array(tbx.query_ball_point(q,r),int);idx=idx[bodyPart[idx]==qpart[i]]
            if len(idx)>=80:break
        if len(idx)<30:continue
        D_=bodyX[idx]-q;A_=np.c_[np.ones(len(idx)),D_];co=np.linalg.lstsq(A_,bodyP[idx],rcond=None)[0]
        n_=SN[i];gg=co[1:]-(co[1:]@n_)*n_;phi0[i]=co[0];G[i]=gg;ok[i]=True;rms[i]=np.sqrt(np.mean((A_@co-bodyP[idx])**2))
    print('armhole samples',len(S),'fitted',ok.sum(),'median rms cyc',np.median(rms[ok]).round(4),'|G| median',np.median(np.linalg.norm(G[ok],axis=1)).round(1))
    # fill unfitted from nearest fitted
    if (~ok).any():
        j=cKDTree(S[ok]).query(S[~ok])[1];phi0[~ok]=phi0[ok][j]+((S[~ok]-S[ok][j])*G[ok][j]).sum(1);G[~ok]=G[ok][j]
    # unwrap anchors along the armhole: BFS over samples within 3 mm, same part; integer corrections only
    from collections import deque
    tsS=cKDTree(S);seen=np.zeros(len(S),bool);jumps=0
    for st in range(len(S)):
        if seen[st]:continue
        seen[st]=True;dq=deque([st])
        while dq:
            i=dq.popleft()
            for j in tsS.query_ball_point(S[i],.003):
                if seen[j] or qpart[j]!=qpart[i]:continue
                pred=phi0[i]+((G[i]+G[j])/2*(S[j]-S[i])).sum();k=np.round(pred-phi0[j])
                if k!=0:jumps+=1
                phi0[j]+=k;seen[j]=True;dq.append(j)
    print('anchor integer corrections',jumps)
    def ext(X,qi):
        d=X-S[qi];n_=SN[qi];dt=d-(d*n_).sum(1)[:,None]*n_;l=np.linalg.norm(d,axis=1);lt=np.linalg.norm(dt,axis=1)
        dt*=(l/np.maximum(lt,1e-9))[:,None];return phi0[qi]+(G[qi]*dt).sum(1)
    # Rasterize the same vertex scalar used for the triangle splits.
    Q=coordinates(P0,F,L,trial)
    field,Msl=texels(g,F,L,SLEEVE,points=Q.astype(np.float32))
    Xs,_=texels(g,F,L,SLEEVE,points=P)
    ys,xs=np.where(Msl);Xv=Xs[Msl]
    long,offset,sd=field[Msl].T;d,ni=ts.query(Xv)
    width=.016
    inb=sd<width+.002
    outer=sd>width-.002
    oldph=np.full(Msl.shape,np.nan);origpart=np.full(Msl.shape,-1,int)
    for k in SLEEVE:
        _,Mk=texels(g,F,L,(k,),points=P)
        ph,A,_=demod(tex,Mk);oldph[Mk]=ph[Mk];origpart[Mk]=k
    Nt,_=texels(g,F,L,SLEEVE,points=Nv.astype(np.float32));Nt=Nt[Msl]
    if trial==1:
        phi=poisson(Xv,ys,xs,inb,d,ni,qpart,ext,G,S,n,Nt,outer,oldph[Msl],origpart[Msl])
    else:
        # An armhole cuts the fabric grain. Solve the same posed phase on
        # the cut surface: measured sleeve phase stays Dirichlet on the
        # sleeve chart, and no gradient equation crosses the cut to the torso.
        # Continue the body solution several mm past the cut for mip gutters.
        import seam3
        inb=sd<.007
        phi=seam3.poisson(Xv,ys,xs,inb,d,ni,qpart,ext,G,S,n,Nt)
    col=lookup(phi)
    weight=ramp(offset[inb]/.009)*ramp((width+.002-sd[inb])/.006)
    if trial==2:weight=ramp(offset[inb]/.006)
    before=tex[ys[inb],xs[inb]]
    out[ys[inb],xs[inb]]=before+(col-before)*weight[:,None]
    vert=cKDTree(P[isS]).query(S)[1]
    widths=Q[np.flatnonzero(isS)[vert],1]
    for k in BODY:
        M=Ms[k];y,x=np.where(M);Xb,_=texels(g,F,L,(k,),points=P);db,nj=ts.query(Xb[M])
        e=(db<.006)&np.isfinite(PH[k][y,x])
        w=ramp(widths[nj[e]]/.009)*ramp((.006-db[e])/.002)
        old=tex[y[e],x[e]]
        out[y[e],x[e]]=old+(lookup(PH[k][y[e],x[e]])-old)*w[:,None]
    # Both charts draw from the same phase. The cut supplies two thin
    # independent seam margins and a continuous front-to-underarm tangent.
    w=ramp(offset/.009);maps=[]
    for chart,(amp,center) in enumerate([(.23,-.00045),(.19,.00025)]):
        page=out.copy()
        if trial==2:
            amp=.38 if chart==0 else .30
            if chart==1:
                # Preserve the measured original sleeve dye, weave and small
                # occlusion details on the other bank of the physical cut.
                page[ys,xs]=tex[ys,xs]
        band=w*np.exp(-((sd-center)/.00135)**2)
        page[ys,xs]*=(1-amp*band)[:,None]
        maps.append(np.clip(page,0,255).round().astype(np.uint8))
    res,res2=maps
    allM=Msl.copy()
    for k in BODY:allM|=Ms[k]
    # armhole-local wide padding (mip bleed of the black atlas background drew a dark line on the old seam)
    seamtex=np.zeros((n,n),bool);seamtex[ys[d<.006],xs[d<.006]]=True
    for k in BODY:
        y_,x_=np.where(Ms[k]);Xb_,_=texels(g,F,L,(k,),points=P);db_=ts.query(Xb_[Ms[k]])[0];seamtex[y_[db_<.006],x_[db_<.006]]=True
    wide=cv2.dilate(seamtex.astype(np.uint8),np.ones((2*PADW+1,2*PADW+1),np.uint8)).astype(bool)
    bgk=tex.max(2)<12  # untouched atlas background only
    pad=(cv2.dilate(allM.astype(np.uint8),np.ones((7,7),np.uint8)).astype(bool)|(wide&bgk))&~allM
    _,ind=distance_transform_edt(~allM,return_indices=True);res[pad]=res[ind[0][pad],ind[1][pad]]
    res2[pad]=res2[ind[0][pad],ind[1][pad]]
    cv2.imwrite(dst,np.hstack([res,res2]),[cv2.IMWRITE_PNG_COMPRESSION,7])
if __name__=='__main__':main(sys.argv[1],sys.argv[2],int(sys.argv[3]))
