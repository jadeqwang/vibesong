"""om4x set-in sleeve, v2: move the armhole outward in the TEXTURE only (no vertex moves).
Geometry is the standing pose (posed space), so new body fabric hangs as drawn.
- old armhole = sleeve/body boundary (welded positions, identical skin weights);
- new seam = sleeve texels within D(theta) (mm, along the surface) of the old armhole become body;
- body stripe phase there = local linear extension of the adjacent body panel's measured phase:
  phi(X) = phi_q + G_q . t, fitted per armhole sample q on body texels within 25-40 mm
  (yoke and main body fitted separately); t = (X-q) in q's tangent plane at full length;
- colour from the body palette (phase -> BGR), times the sleeve's own low-frequency shading;
- old armhole painted line erased (body texels within 4 mm repainted the same way);
- new seam drawn as a thin darkening; normals averaged across the old seam where it moved.
usage: seam2.py SRC DST Df Dt Db [--mask SLEEVEMASK.png] [--dark 0.3] [--debug]"""
import sys,os,json,cv2,numpy as np,trimesh
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter,distance_transform_edt
from shirtparts import *
from seam import demod
def Dfun(q,c,Df,Dt,Db):
    th=np.degrees(np.arctan2(q[:,1]-c[1],q[:,2]-c[2]))  # posed: 0 front, 90 top, ±180 back, -90 underarm
    kn=[-180,-150,-120,-90,-45,0,40,65,95,135,180];val=[Db,.5*Db,0,0,.55*Df,Df,Df,.35*Df,Dt,Db,Db]
    return np.interp(th,kn,val)/1000
def main(src,dst,Df,Dt,Db,maskout=None,dark=.3,debug=False):
    g,P0,F,L=load(src);P=posed(src,P0);n=2048;im=image_ref(g,'MaxShirt');tex=read(g,im);out=tex.astype(float)
    E=np.sort(F[:,[0,1,1,2,2,0]].reshape(-1,2),1);u,c=np.unique(E,axis=0,return_counts=True);bnd=u[c==1]
    isS=np.isin(L,SLEEVE);isB=np.isin(L,BODY);bidx=np.flatnonzero(isB);tb=cKDTree(P[isB])
    dd,_=tb.query(P);sb=bnd[isS[bnd[:,0]]&isS[bnd[:,1]]];arm=sb[(dd[sb[:,0]]<.006)&(dd[sb[:,1]]<.006)]
    t=np.linspace(0,1,12)[:,None,None];S=(P[arm[:,0]][None]*(1-t)+P[arm[:,1]][None]*t).reshape(-1,3)
    S=np.unique(np.round(S,5),axis=0);ts=cKDTree(S)
    Nv=trimesh.Trimesh(P,F,process=False).vertex_normals;SN=Nv[bidx[tb.query(S)[1]]]
    centre={s:S[np.sign(S[:,0])==s].mean(0) for s in (1,-1)}
    # measured phase on body texels, yoke separate
    bodyX=[];bodyP=[];bodyPart=[];bodyC=[];Ms={}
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
            ph,A,_=demod(tex,sel);m=sel&(A>np.percentile(A[sel],20))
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
    def ext(X,qi):
        d=X-S[qi];n_=SN[qi];dt=d-(d*n_).sum(1)[:,None]*n_;l=np.linalg.norm(d,axis=1);lt=np.linalg.norm(dt,axis=1)
        dt*=(l/np.maximum(lt,1e-9))[:,None];return phi0[qi]+(G[qi]*dt).sum(1)
    def Dof(q):
        D=np.zeros(len(q));sd=np.sign(q[:,0])
        for s in (1,-1):D[sd==s]=Dfun(q[sd==s],centre[s],Df,Dt,Db)
        return D
    # sleeve texels
    Xs,Msl=texels(g,F,L,SLEEVE,points=P);ys,xs=np.where(Msl);Xv=Xs[Msl]
    d,ni=ts.query(Xv);D=Dof(S[ni]);inb=d<D
    lum=tex.astype(float).mean(2);sh=gaussian_filter(lum*Msl,6)/np.maximum(gaussian_filter(Msl*1.,6),1e-3);ref=np.median(sh[Msl])
    col=lookup(ext(Xv[inb],ni[inb]))*np.clip(sh[ys[inb],xs[inb]]/ref,.85,1.1)[:,None]
    if debug:col=np.stack([np.zeros(inb.sum()),(ext(Xv[inb],ni[inb])%1>.5)*255,np.full(inb.sum(),255)],1)
    out[ys[inb],xs[inb]]=col
    print('new body texels',inb.sum())
    # erase the old armhole line on body texels where the seam moved
    for k in BODY:
        M=Ms[k];y,x=np.where(M);Xb,_=texels(g,F,L,(k,),points=P);Xb=Xb[M];db,nj=ts.query(Xb);e=(db<.004)&(Dof(S[nj])>.004)
        out[y[e],x[e]]=lookup(ext(Xb[e],nj[e]))*np.clip(lum[y[e],x[e]]/np.median(lum[M]),.85,1.1)[:,None]
    # new seam line
    sg=(d-D)*1000;band=np.exp(-(sg/1.0)**2)*np.clip((D-.002)/.006,0,1);out[ys,xs]*=(1-dark*band)[:,None]
    res=np.clip(out,0,255).round().astype(np.uint8)
    allM=Msl.copy()
    for k in BODY:allM|=Ms[k]
    pad=cv2.dilate(allM.astype(np.uint8),np.ones((7,7),np.uint8)).astype(bool)&~allM
    _,ind=distance_transform_edt(~allM,return_indices=True);res[pad]=res[ind[0][pad],ind[1][pad]]
    # normals across the old seam
    at=primitive(g,'MaxShirt')['attributes'];N=g.get(at['NORMAL']).copy()
    si_=np.flatnonzero(isS);dp,jp=tb.query(P[si_]);pr_=dp<1e-5;a_=si_[pr_];b_=bidx[jp[pr_]];mv=Dof(P[a_])>.004
    avg=N[a_[mv]]+N[b_[mv]];avg/=np.linalg.norm(avg,axis=1)[:,None];N[a_[mv]]=avg;N[b_[mv]]=avg;g.put(at['NORMAL'],N.astype(np.float32))
    write(g,im,res);g.save(dst)
    if maskout:
        mk=np.zeros((n,n),np.uint8);mk[ys[~inb],xs[~inb]]=255;cv2.imwrite(maskout,mk)
    json.dump(dict(Df=Df,Dt=Dt,Db=Db,dark=dark,new_body_texels=int(inb.sum()),normals_averaged=int(mv.sum())),open(dst[:-4]+'.json','w'))
if __name__=='__main__':
    a=sys.argv[1:];kw={}
    if '--mask' in a:i=a.index('--mask');kw['maskout']=a[i+1];a=a[:i]+a[i+2:]
    if '--dark' in a:i=a.index('--dark');kw['dark']=float(a[i+1]);a=a[:i]+a[i+2:]
    if '--debug' in a:a.remove('--debug');kw['debug']=True
    main(a[0],a[1],*map(float,a[2:5]),**kw)
