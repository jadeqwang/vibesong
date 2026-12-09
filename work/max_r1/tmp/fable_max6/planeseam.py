"""fm6x set-in sleeve: planar armhole seam + one straight stripe grain per bank. Texture and normals only, no vertex moves.
Per side the seam is plane(U,F,B) ∩ shirt in the posed standing space:
  U = lowest point of the old armhole ring (armpit), F/B = points at height YREF on the front/back with lateral |x| = xF / xB.
Sleeve texels inboard of the plane become body fabric with phase = one linear fit per (side, body part) of the measured body phase
(g horizontal for front/back so stripes are vertical; free for the yoke). Body texels near the old ring blend measured -> fitted.
usage: planeseam.py SRC DST xF xB [--mask out.png] [--dark .3] [--debug]"""
import sys,os,json,cv2,numpy as np,trimesh
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt
from shirtparts import *
from seam import demod
YREF=float(os.environ.get('YREF',1.22));RFIT=float(os.environ.get('RFIT',.045));RBL=float(os.environ.get('RBL',.03))
SEAMW=float(os.environ.get('SEAMW',.0009));PADW=int(os.environ.get('PADW',24));ZF=.03;ZB=-.10;RBLB=float(os.environ.get('RBLB',.007));WSIG=float(os.environ.get('WSIG',.02))
def sstep(t):
    t=np.clip(t,0,1);return t*t*(3-2*t)
def main(src,dst,xF,xB,maskout=None,dark=.3,debug=False):
    g,P0,F,L=load(src);P=posed(src,P0);n=2048;im=image_ref(g,'MaxShirt');tex=read(g,im);out=tex.astype(float)
    E=np.sort(F[:,[0,1,1,2,2,0]].reshape(-1,2),1);u,c=np.unique(E,axis=0,return_counts=True);bnd=u[c==1]
    isS=np.isin(L,SLEEVE);isB=np.isin(L,BODY);bidx=np.flatnonzero(isB);tb=cKDTree(P[isB])
    dd,_=tb.query(P);sb=bnd[isS[bnd[:,0]]&isS[bnd[:,1]]];arm=sb[(dd[sb[:,0]]<.006)&(dd[sb[:,1]]<.006)]
    t=np.linspace(0,1,12)[:,None,None];S=(P[arm[:,0]][None]*(1-t)+P[arm[:,1]][None]*t).reshape(-1,3)
    S=np.unique(np.round(S,5),axis=0);ts=cKDTree(S);sS=np.sign(S[:,0])
    # planes
    plane={}
    for s in (1,-1):
        q=S[sS==s];U=q[np.argsort(q[:,1])[:8]].mean(0)
        Fp=np.array([s*xF,YREF,ZF]);Bp=np.array([s*xB,YREF,ZB]);nrm=np.cross(Fp-U,Bp-U);nrm/=np.linalg.norm(nrm)
        if nrm[0]*s<0:nrm=-nrm
        plane[s]=(U,nrm);print('side',s,'U',U.round(4),'normal',nrm.round(3),'tilt from vertical deg',np.degrees(np.arcsin(abs(nrm[1]))).round(1))
    def sdist(X):
        s=np.sign(X[:,0]);o=np.zeros(len(X))
        for k in (1,-1):
            U,nrm=plane[k];m=s==k;o[m]=(X[m]-U)@nrm
        return o
    Useam={k:plane[k][0][1] for k in plane}
    # ring sample: how far the seam moves there (0 = old ring stays the seam)
    mq=np.clip((-sdist(S)-.002)/.006,0,1)
    print('ring samples',len(S),'moved',(mq>.5).sum(),'max inboard mm',(-sdist(S)).max().round(4)*1000,'outboard max mm',sdist(S).max().round(4)*1000)
    # measured body phase per part
    Nv=trimesh.Trimesh(P,F,process=False).vertex_normals
    from scipy.ndimage import gaussian_filter
    parts={}  # code -> dict(X,ph,ys,xs)
    for k in BODY:
        X,M=texels(g,F,L,(k,),points=P);yoke=np.zeros_like(M)
        if k==0:
            a=tex.astype(float);ch=gaussian_filter(a[...,0]-a[...,2],1.5);gy,gx=np.gradient(ch)
            yoke=(gaussian_filter(gy*gy*M,8)>1.5*gaussian_filter(gx*gx*M,8))&M
            X0,_=texels(g,F,L,(0,));yoke&=(X0[...,1]>1.2)
            yoke=cv2.morphologyEx(yoke.astype(np.uint8),cv2.MORPH_OPEN,np.ones((9,9),np.uint8)).astype(bool)
        for part,sel in ((0,M&~yoke),(1,yoke)):
            if sel.sum()<500:continue
            ph,A,_=demod(tex,sel);ys,xs=np.where(sel);good=A[ys,xs]>np.percentile(A[sel],20)
            parts[k*10+part]=dict(X=X[sel],ph=ph[ys,xs],ys=ys,xs=xs,good=good,col=tex[ys,xs].astype(float))
    allX=np.vstack([p['X'] for p in parts.values()]);allPart=np.concatenate([np.full(len(p['X']),c) for c,p in parts.items()]);tbx=cKDTree(allX)
    dS=ts.query(allX)[0];allph=np.concatenate([p['ph'] for p in parts.values()]);allcol=np.vstack([p['col'] for p in parts.values()])
    allgood=np.concatenate([p['good'] for p in parts.values()])
    near=(dS<.07)&(allPart%10==0)&allgood;bins=((allph[near]%1)*64).astype(int)
    pal=np.array([np.median(allcol[near][bins==j],0) for j in range(64)]);pal=np.vstack([pal,pal[:1]])
    lookup=lambda p:np.stack([np.interp((p%1)*64,np.arange(65),pal[:,i]) for i in range(3)],1)
    qpart=allPart[tbx.query(S)[1]]
    # one linear fit per (side, part)
    fit={}
    for s in (1,-1):
        for code in parts:
            m=(allPart==code)&allgood&(np.sign(allX[:,0])==s)&(dS<RFIT)
            if code%10==0:m&=allX[:,1]>Useam[s]+.015
            if m.sum()<300:continue
            X=allX[m];c0=X.mean(0);D=X-c0;wt=np.exp(-(dS[m]/WSIG)**2)
            if code%10==0:
                # circular fit (immune to stripe forks / unwrap jumps): maximise |mean exp(2 pi i (ph - g.D))|
                z=np.exp(2j*np.pi*allph[m]);best=(0,0,0)
                for step,span in ((2.,70.),(.25,3.)):
                    gx0,gz0=best[1],best[2];ax=np.arange(-span,span+step/2,step)
                    GX,GZ=np.meshgrid(gx0+ax,gz0+ax,indexing='ij');R=np.zeros(GX.shape)
                    for i in range(GX.shape[0]):
                        R[i]=abs((wt[None,:]*z[None,:]*np.exp(-2j*np.pi*(GX[i][:,None]*D[:,0][None,:]+GZ[i][:,None]*D[:,2][None,:]))).sum(1))/wt.sum()
                    i,j=np.unravel_index(R.argmax(),R.shape);best=(R[i,j],GX[i,j],GZ[i,j])
                gvec=np.array([best[1],0,best[2]]);b0=np.angle((wt*z*np.exp(-2j*np.pi*(D@gvec))).sum())/(2*np.pi)
                co=[b0];res=(allph[m]-b0-D@gvec+.5)%1-.5;print('   coherence',round(best[0],3))
            else:
                A=np.c_[np.ones(len(D)),D];sw=np.sqrt(wt);co,_,_,_=np.linalg.lstsq(A*sw[:,None],allph[m]*sw,rcond=None);res=A@co-allph[m];gvec=co[1:]
            fit[(s,code)]=(c0,co[0],gvec)
            print('fit side',s,'part',code,'n',m.sum(),'g',gvec.round(1),'pitch mm',(1000/np.linalg.norm(gvec)).round(1),'rms cyc',np.sqrt((res**2).mean()).round(3),'p95',np.percentile(abs(res),95).round(3))
    def phifit(X,code):
        o=np.full(len(X),np.nan);s=np.sign(X[:,0])
        for (k,cd),(c0,b,gv) in fit.items():
            m=(s==k)&(code==cd);o[m]=b+(X[m]-c0)@gv
        return o
    # sleeve texels that become body
    Xs,Msl=texels(g,F,L,SLEEVE,points=P);ys,xs=np.where(Msl);Xv=Xs[Msl];sd=sdist(Xv);d,ni=ts.query(Xv)
    side=np.sign(Xv[:,0]);ub=np.where(side>0,Useam[1],Useam[-1])
    inb=(sd<0)&(Xv[:,1]>ub+.004)&(d<.09)
    code=qpart[ni];phi=phifit(Xv[inb],code[inb]);bad=~np.isfinite(phi)
    if bad.any():print('WARNING strip texels without fit',bad.sum());phi[bad]=0
    col=lookup(phi)
    if debug:col=np.stack([np.zeros(inb.sum()),(phi%1>.5)*255,np.full(inb.sum(),255)],1)
    out[ys[inb],xs[inb]]=col;print('new body texels',inb.sum())
    # body texels near the moved part of the old ring: blend measured -> fitted phase, repaint (erases the old painted line)
    nb=0
    for cd,p in parts.items():
        db,nj=ts.query(p['X']);w=(1-sstep(db/(RBL if cd>=10 else RBLB)))*mq[nj];m=(w>0)&np.isfinite(p['ph'])
        pf=phifit(p['X'][m],np.full(m.sum(),cd));ok=np.isfinite(pf);idx=np.flatnonzero(m)[ok]
        ph=pf[ok]+(1-w[idx])*((p['ph'][idx]-pf[ok]+.5)%1-.5)
        hard=(db[idx]<.004)  # the old painted line itself
        c_=lookup(ph);keep=np.clip(1-w[idx]*3,0,1)[:,None]*(~hard)[:,None]
        out[p['ys'][idx],p['xs'][idx]]=c_*(1-keep)+p['col'][idx]*keep;nb+=len(idx)
        if len(idx):print('part',cd,'blend texels',len(idx),'max |meas-fit| cyc at w>.5',np.nanpercentile(abs((p['ph'][idx]-pf[ok]+.5)%1-.5)[w[idx]>.5],[50,95]).round(3) if (w[idx]>.5).any() else 0)
    # new seam line on sleeve-component texels along the plane
    band=np.exp(-(sd/SEAMW)**2)*np.clip((d-.001)/.004,0,1)*(Xv[:,1]>ub+.002)*(d<.09)
    out[ys,xs]*=(1-dark*band)[:,None]
    res=np.clip(out,0,255).round().astype(np.uint8)
    allM=Msl.copy()
    for k in BODY:allM|=texels(g,F,L,(k,))[1]
    seamtex=np.zeros((n,n),bool);seamtex[ys[d<.006],xs[d<.006]]=True
    for cd,p in parts.items():
        nr=ts.query(p['X'])[0]<.006;seamtex[p['ys'][nr],p['xs'][nr]]=True
    wide=cv2.dilate(seamtex.astype(np.uint8),np.ones((2*PADW+1,2*PADW+1),np.uint8)).astype(bool)
    bgk=tex.max(2)<12
    pad=(cv2.dilate(allM.astype(np.uint8),np.ones((7,7),np.uint8)).astype(bool)|(wide&bgk))&~allM
    _,ind=distance_transform_edt(~allM,return_indices=True);res[pad]=res[ind[0][pad],ind[1][pad]]
    # normals: average across the old ring where it is no longer the seam
    at=primitive(g,'MaxShirt')['attributes'];N=g.get(at['NORMAL']).copy()
    si_=np.flatnonzero(isS);dp,jp=tb.query(P[si_]);pr_=dp<1e-5;a_=si_[pr_];b_=bidx[jp[pr_]];mv=mq[ts.query(P[a_])[1]]>.5
    avg=N[a_[mv]]+N[b_[mv]];avg/=np.linalg.norm(avg,axis=1)[:,None];N[a_[mv]]=avg;N[b_[mv]]=avg;g.put(at['NORMAL'],N.astype(np.float32))
    write(g,im,res);g.save(dst)
    if maskout:
        mk=np.zeros((n,n),np.uint8);mk[ys[~inb],xs[~inb]]=255;cv2.imwrite(maskout,mk)
    json.dump(dict(xF=xF,xB=xB,YREF=YREF,dark=dark,new_body_texels=int(inb.sum()),blend_body_texels=int(nb),normals_averaged=int(mv.sum()),
        planes={str(k):dict(U=plane[k][0].tolist(),n=plane[k][1].tolist()) for k in plane}),open(dst[:-4]+'.json','w'),indent=1)
if __name__=='__main__':
    a=sys.argv[1:];kw={}
    if '--mask' in a:i=a.index('--mask');kw['maskout']=a[i+1];a=a[:i]+a[i+2:]
    if '--dark' in a:i=a.index('--dark');kw['dark']=float(a[i+1]);a=a[:i]+a[i+2:]
    if '--debug' in a:a.remove('--debug');kw['debug']=True
    main(a[0],a[1],float(a[2]),float(a[3]),**kw)
