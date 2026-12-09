"""om4x set-in sleeve: move the armhole outward in the TEXTURE only.
No vertex moves. Sleeve texels inboard of the new seam are repainted with the adjacent
body panel's stripes, whose phase is fitted as a smooth 3D field on that panel and
extrapolated; sleeve fabric outboard keeps its original texels (so sleeve stripes stay
exactly as before). The old armhole line is erased and the seam profile is redrawn on the
new boundary.  usage: seam.py SRC DST [Dfront_mm Dtop_mm Dback_mm] [--mask MASKPNG]"""
import sys,json,cv2,numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from skimage.restoration import unwrap_phase
from shirtparts import *
def demod(tex,M):
    """Stripe phase (cycles) of a texture island by complex demodulation + 2D unwrap."""
    y,x=np.where(M);sl=np.s_[y.min()-4:y.max()+5,x.min()-4:x.max()+5];m=M[sl]
    a=tex[sl].astype(float);chroma=a[...,0]-a[...,2];sig=(chroma-np.median(chroma[m]))*m
    S=1024;pw=abs(np.fft.rfft2(sig,s=(S,S)));fy=np.fft.fftfreq(S)[:,None];fx=np.fft.rfftfreq(S)[None,:]
    f=np.hypot(fy,fx);pw[(f<.01)|(f>.085)]=0;iy,ix=np.unravel_index(pw.argmax(),pw.shape);u,v=fx[0,ix],fy[iy,0]
    yy,xx=np.indices(m.shape);ph=2*np.pi*(xx*u+yy*v)
    fld=gaussian_filter(sig*np.exp(-1j*ph),.44/np.hypot(u,v))/np.maximum(gaussian_filter(m.astype(float),.44/np.hypot(u,v)),1e-3)
    ang=unwrap_phase(np.ma.array(np.angle(fld*np.exp(1j*ph)),mask=~m)).data/(2*np.pi)
    amp=abs(fld)
    out=np.full(M.shape,np.nan);out[sl][m]=ang[m];A=np.zeros(M.shape);A[sl][m]=amp[m]
    return out,A,(u,v)
def polyfeat(X,deg=3):
    x,y,z=(X-[0,1.2,0]).T*10;cols=[]
    for i in range(deg+1):
        for j in range(deg+1-i):
            for k in range(deg+1-i-j):cols.append(x**i*y**j*z**k)
    return np.stack(cols,1)
def pf(X,coef):
    return polyfeat(X,3 if len(coef)==20 else 2)
def grad(coef,X,h=1e-3):
    g=np.zeros_like(X)
    for i in range(3):
        e=np.zeros(3);e[i]=h;g[:,i]=(pf(X+e,coef)@coef-pf(X-e,coef)@coef)/(2*h)
    return g
def extend(coef,X,q,nq):
    """phase(X)=phase(q)+grad_t(q).t, t = (X-q) projected to q's tangent plane, rescaled to |X-q|."""
    d=X-q;dt=d-(d*nq).sum(1)[:,None]*nq;l=np.linalg.norm(d,axis=1);lt=np.linalg.norm(dt,axis=1)
    dt=dt*(l/np.maximum(lt,1e-9))[:,None];G=grad(coef,q);G=G-(G*nq).sum(1)[:,None]*nq
    return pf(q,coef)@coef+(G*dt).sum(1)
def Dfun(q,c,Df,Dt,Db):
    th=np.degrees(np.arctan2(q[:,1]-c[1],q[:,2]-c[2]))  # 0 front, 90 top, ±180 back, -90 underarm
    kn=[-180,-150,-120,-90,-45,0,40,65,95,135,180];val=[Db,.5*Db,0,0,.55*Df,Df,Df,.35*Df,Dt,Db,Db]
    return np.interp(th,kn,val)/1000
SEAMDARK=.3
import os
POSED=os.environ.get('SEAMREST')!='1'
DEBUG=os.environ.get('SEAMDEBUG')=='1'
def main(src,dst,Df=30,Dt=30,Db=6,maskout=None):
    g,P0,F,L=load(src);n=2048;P=posed(src,P0) if POSED else P0;im=image_ref(g,'MaxShirt');tex=read(g,im);out=tex.astype(float)
    E=np.sort(F[:,[0,1,1,2,2,0]].reshape(-1,2),1);u,c=np.unique(E,axis=0,return_counts=True);bnd=u[c==1]
    isS=np.isin(L,SLEEVE);isB=np.isin(L,BODY);tb=cKDTree(P[isB]);bidx=np.flatnonzero(isB)
    dd,nb=tb.query(P);sb=bnd[isS[bnd[:,0]]&isS[bnd[:,1]]];arm=sb[(dd[sb[:,0]]<.006)&(dd[sb[:,1]]<.006)]
    t=np.linspace(0,1,12)[:,None,None];S=(P[arm[:,0]][None]*(1-t)+P[arm[:,1]][None]*t).reshape(-1,3)
    Scomp=L[bidx[tb.query(S)[1]]];centre={s:S[np.sign(S[:,0])==s].mean(0) for s in (1,-1)}
    ts=cKDTree(S)
    import trimesh;Nall=trimesh.Trimesh(P,F,process=False).vertex_normals;SN=Nall[bidx[tb.query(S)[1]]]
    # body panel phase fields
    fits={};body_maps={}
    for k in BODY:
        X,M=texels(g,F,L,(k,),points=P)
        a=tex.astype(float);ch=gaussian_filter(a[...,0]-a[...,2],1.5)
        gy,gx=np.gradient(ch);Jxx=gaussian_filter(gx*gx*M,8);Jyy=gaussian_filter(gy*gy*M,8)
        horiz=(Jyy>1.5*Jxx)&M&(X[...,1]>1.2)&(X[...,2]<-.03) if k==0 else np.zeros_like(M)
        horiz=cv2.morphologyEx(horiz.astype(np.uint8),cv2.MORPH_OPEN,np.ones((9,9),np.uint8)).astype(bool)
        ph=np.full(M.shape,np.nan)
        for part,sel in (('main',M&~horiz),('yoke',horiz)):
            if sel.sum()<500:continue
            p_,A,uv=demod(tex,sel);ph[sel]=p_[sel]
            m=sel&(A>np.percentile(A[sel],30))
            Xm=X[m];near=ts.query(Xm)[0]<.09;Xm=Xm[near];pv=p_[m][near]
            for s in ((1,-1) if k==0 else (np.sign(X[M][:,0].mean()),)):
                ss=np.sign(Xm[:,0])==s
                if ss.sum()<300:continue
                A_=polyfeat(Xm[ss],2 if part=='yoke' else 3);coef=np.linalg.lstsq(A_,pv[ss],rcond=None)[0];res=pv[ss]-A_@coef
                fits[(k,part,int(s))]=coef;print(k,part,s,'n',ss.sum(),'resid cyc rms',np.sqrt(np.mean(res**2)).round(3))
        body_maps[k]=(X,M,ph,horiz)
        if k==0:
            dbg=tex.copy();dbg[horiz]=dbg[horiz]//2+np.array([0,0,120],np.uint8);y0,x0=np.where(M)
            cv2.imwrite('tmp/yoke_dbg2.jpg',dbg[y0.min():y0.max(),x0.min():x0.max()])
    # palette: colour vs phase (mod 1) from body texels near armhole
    allc=[];allp=[]
    for k,(X,M,ph,hz) in body_maps.items():
        m=M&np.isfinite(ph)&~hz;near=ts.query(X[m])[0]<.09;allc.append(tex[m][near]);allp.append(ph[m][near]%1)
    allc=np.vstack(allc).astype(float);allp=np.concatenate(allp);bins=(allp*64).astype(int)
    pal=np.array([np.median(allc[bins==j],0) for j in range(64)]);pal=np.vstack([pal,pal[:1]])
    lookup=lambda p:np.stack([np.interp((p%1)*64,np.arange(65),pal[:,i]) for i in range(3)],1)
    # yoke classifier in 3D: nearest body texel labels
    bx=[];bl=[]
    for k,(X,M,ph,hz) in body_maps.items():bx.append(X[M]);bl.append(np.where(hz[M],10+k,k))
    tbt=cKDTree(np.vstack(bx));blab=np.concatenate(bl)
    # sleeve texels
    Xs,Ms=texels(g,F,L,SLEEVE,points=P);ys,xs=np.where(Ms);Xv=Xs[Ms]
    d,ni=ts.query(Xv);q=S[ni];side=np.sign(q[:,0]).astype(int)
    D=np.zeros(len(Xv))
    for s in (1,-1):D[side==s]=Dfun(q[side==s],centre[s],Df,Dt,Db)
    inb=d<D
    # luminance shading of original sleeve (stripe-free) to keep folds/shadows
    lum=tex.astype(float).mean(2);sh=gaussian_filter(lum*Ms,6)/np.maximum(gaussian_filter(Ms*1.,6),1e-3)
    ref=np.median(sh[Ms])
    lab=blab[tbt.query(Xv[inb])[1]]
    newc=np.zeros((inb.sum(),3))
    Xi=Xv[inb];si=side[inb]
    for (k,part,s),coef in fits.items():
        lk=(10+k) if part=='yoke' else k
        sel=(lab==lk)&(si==s)
        if sel.any():newc[sel]=lookup(extend(coef,Xi[sel],q[inb][sel],SN[ni[inb]][sel]))
    if DEBUG:
        colors={0:(0,0,255),1:(0,255,0),2:(255,0,0),10:(0,255,255)}
        for lk,cc in colors.items():newc[lab==lk]=cc
    miss=(newc.sum(1)==0);print('new-body texels',inb.sum(),'unassigned',miss.sum())
    # local shading ratio (clipped) from sleeve, mild
    ratio=np.clip(sh[ys[inb],xs[inb]]/ref,.85,1.1)
    if DEBUG:ratio[:]=1
    col=newc*ratio[:,None]
    keep=~miss;yi,xi=ys[inb][keep],xs[inb][keep];out[yi,xi]=col[keep]
    # seam line: darken a thin band on both sides of the new boundary (sleeve side texels only near s=0)
    sgn=(d-D)*1000  # mm, <0 inside new body
    band=np.exp(-(sgn/1.0)**2)*np.clip((D-.002)/.006,0,1)
    out[ys,xs]*=(1-SEAMDARK*band)[:,None]
    # erase old armhole line on body texels where seam moved: repaint body texels within 4mm of old boundary
    for k,(X,M,ph,hz) in body_maps.items():
        y,x=np.where(M);Xb=X[M];db,nj=ts.query(Xb);qq=S[nj];sd=np.sign(qq[:,0]).astype(int)
        Dq=np.zeros(len(Xb))
        for s in (1,-1):Dq[sd==s]=Dfun(qq[sd==s],centre[s],Df,Dt,Db)
        e=(db<.004)&(Dq>.004)
        if not e.any():continue
        l2=blab[tbt.query(Xb[e])[1]];c2=np.zeros((e.sum(),3));X2=Xb[e];s2=sd[e]
        for (kk,part,s),coef in fits.items():
            lk=(10+kk) if part=='yoke' else kk;sel=(l2==lk)&(s2==s)
            if sel.any():c2[sel]=lookup(extend(coef,X2[sel],qq[e][sel],SN[nj[e]][sel]))
        okk=c2.sum(1)>0;w=np.clip(1-db[e]/.004,0,1)[:,None]*.0+1
        out[y[e][okk],x[e][okk]]=c2[okk]
        print('body edge texels repainted',k,okk.sum())
    res=np.clip(out,0,255).round().astype(np.uint8)
    # pad: re-dilate islands so edge bleeding uses new colours
    allM=np.zeros((n,n),bool)
    for k,(X,M,ph,hz) in body_maps.items():allM|=M
    allM|=Ms
    pad=cv2.dilate(allM.astype(np.uint8),np.ones((7,7),np.uint8)).astype(bool)&~allM
    from scipy.ndimage import distance_transform_edt
    _,ind=distance_transform_edt(~allM,return_indices=True)
    res[pad]=res[ind[0][pad],ind[1][pad]]
    at=primitive(g,'MaxShirt')['attributes'];N=g.get(at['NORMAL']).copy()
    si_=np.flatnonzero(isS);dpair,jp=tb.query(P[si_]);pr_=dpair<1e-5;a_=si_[pr_];b_=bidx[jp[pr_]]
    qa=P[a_];Da=np.array([Dfun(qa[i:i+1],centre[int(np.sign(qa[i,0]))],Df,Dt,Db)[0] for i in range(len(qa))])
    mv=Da>.004;avg=N[a_[mv]]+N[b_[mv]];avg/=np.linalg.norm(avg,axis=1)[:,None];N[a_[mv]]=avg;N[b_[mv]]=avg
    g.put(at['NORMAL'],N.astype(np.float32));print('normals averaged at',mv.sum(),'of',len(a_),'seam pairs')
    write(g,im,res);g.save(dst)
    if maskout:
        mk=np.zeros((n,n),np.uint8);mk[ys[~inb],xs[~inb]]=255;cv2.imwrite(maskout,mk)
    json.dump(dict(Df=Df,Dt=Dt,Db=Db,new_body_texels=int(inb.sum())),open(dst.replace('.glb','.json'),'w'))
if __name__=='__main__':
    a=sys.argv[1:];mo=None
    if '--mask' in a:i=a.index('--mask');mo=a[i+1];a=a[:i]+a[i+2:]
    main(a[0],a[1],*map(float,a[2:5]),maskout=mo) if len(a)>2 else main(a[0],a[1],maskout=mo)
