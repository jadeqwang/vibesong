# build.py TAG [k=v ...] : assemble the hair (shell edits + scalp cap with drawing-baked alpha) -> out/TAG_hair.npz + out/TAG_alpha.png (Blender coords)
import sys, cv2, time; sys.path.insert(0,'/home/jade/Documents/vibesong/work/jade_r15/hair2'); from h2lib import *
from matte import matte_final
from scipy.ndimage import map_coordinates
TAG=sys.argv[1]; A=dict(agree_px=9, agree_nd=0.5, sub=1, min_comp=40, blur=0.8, sc_fx=0.03, sc_wp=5, sc_it=7, sc_step=0.6, sc_lam=0.3, sc_max=30, sc_ymax=700, vpow=40, trim=0.5, trim_gap=0.015, ear_r=0.006, cap_off=0.0015, zmin=1.345, ring=3, texw=2048, texh=2048)
for s in sys.argv[2:]: k,v=s.split('='); A[k]=float(v)
D=np.load(H2+'/out/h4_dump.npz'); bv=D['bV']; bN=D['bN']; bP=D['bP']; EZ=np.load(H2+'/out/ear.npz')
hv=D['hV'].copy(); hP=D['hP']; hUV=D['hUV'][D['hPL']]; hLN=D['hLN'][D['hPL']]; hFlow=D['hFlow'][:,:3].copy(); hW=D['hW']; G=list(D['hG'])
TW,TH=int(A['texw']),int(A['texh']); CAPV=0.26; ZLO=1.34
fit=np.load(W+'/build/h4_fit.npz'); ec=g2b(fit['ec'])          # eye centres, blender coords
log=lambda *a: print('BUILD',*a,flush=True)
# ---------------------------------------------------------------- shell stages (see shell.py)
import shell
# ---------------------------------------------------------------- scalp cap
y0=0.02
def cyl(p):
    th=np.arctan2(p[...,0],-(p[...,1]-y0)); return th, np.stack([th/(2*np.pi)+0.5,(p[...,2]-ZLO)/(1.63-ZLO)*CAPV],-1)
from scipy.spatial import cKDTree
thin=np.where(EZ['thin'])[0]; dth,_=cKDTree(bv[thin]).query(bv); ear=(dth<A['ear_r'])&(np.abs(bv[:,0])>0.05)   # auricle = thin flap verts + a margin; the skull under / behind it gets cap
ok=(bv[:,2]>A['zmin'])&~ear
# outer surface only: outward ray must not hit the body within 3 cm (mouth bag, eye sockets, nostrils)
hd=np.where(ok)[0]; bt=D['bT']; bt_h=bt[bv[bt][:,:,2].min(1)>1.25]
t,_=raycast(bv[hd]+bN[hd]*3e-4,bN[hd],bv,bt_h); ok[hd[t<0.03]]=False
q=bP[ok[bP].all(1)]; log('cap candidate quads',len(q))
views=V5; M={v:matte_final(v) for v in views}; C={v:cam(v) for v in views}
Md={v:cv2.dilate(M[v],cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*int(A['agree_px'])+1,)*2)) for v in views}
def alpha_at(P,N):
    num=np.zeros(len(P)); den=np.zeros(len(P)); agree=np.ones(len(P))
    for v in views:
        c=C[v]; nd=N@camdir_b(c); w=np.clip(nd,0,1)**A['vpow']; p=proj(c,P)
        a=map_coordinates(M[v],[p[:,1],p[:,0]],order=1,mode='nearest')
        inb=(p[:,0]>1)&(p[:,0]<1022)&(p[:,1]>1); w=w*inb; num+=w*a; den+=w
        # consensus: hair that hangs free in front of the skin in one view must not be baked onto the skin. Every view that sees the texel well
        # (n.d > agree_nd) has to show hair within agree_px of it.
        ad=map_coordinates(Md[v],[p[:,1],p[:,0]],order=1,mode='nearest'); see=inb&(nd>A['agree_nd']); agree=np.where(see,np.minimum(agree,ad),agree)
    low=np.clip((1.455-P[:,2])/0.015,0,1); num*=1-low*(1-agree)   # only below ear-top level (jaw, neck, under the ear): above it the temple strands of the most face-on view are kept
    for d,a,m in ((np.array([0,1.,0]),1.0,P[:,1]>0.03),(np.array([0,0,1.]),1.0,P[:,2]>1.56),(np.array([0,0,-1.]),0.0,True)):   # priors: back and top are hair, underside is skin
        w=np.clip(N@d,0,1)**A['vpow']*0.5*m; num+=w*a; den+=w
    a=num/np.maximum(den,1e-9)
    # brows / eyes / lashes live in the skin texture: no hair alpha there (3D boxes on the model)
    sm=lambda x,lo,hi: np.clip((x-lo)/(hi-lo),0,1)
    for e in ec:   # feathered (3 mm) so no box edge shows
        dx=np.abs(P[:,0]-e[0]); dz=P[:,2]-e[2]; front=sm(-P[:,1],0.015,0.03)
        eye=(1-sm(dx,0.023,0.027))*(1-sm(np.abs(dz),0.018,0.022))
        brow=(1-sm(dx,0.036,0.040))*sm(dz,0.012,0.016)*(1-sm(dz,0.040,0.045))*(1-sm(np.abs(P[:,0]),abs(e[0])+0.012,abs(e[0])+0.018))
        lash=(1-sm(dx,0.038,0.043))*(1-sm(np.abs(dz),0.017,0.021))   # lash tails
        a=a*(1-np.maximum(np.maximum(eye,lash),brow)*front)
    a[(P[:,1]<0.0)&(P[:,2]<1.395)]=0            # front of the neck / under the jaw: skin (the drawing's black top is not hair)
    a[(np.abs(P[:,0])<0.045)&(P[:,1]<-0.03)&(P[:,2]<1.50)]=0   # nose, mouth, chin
    return a
av=alpha_at(bv,bN)
A['_av']=av; A['_ok']=ok; A['_bN']=bN
hv,hP,hUV,hLN,hFlow,hW=shell.run(A,hv,hP,hUV,hLN,hFlow,hW,bv,D['bT'],log)
# ---- all candidate quads get a chart + baked alpha first; quads are then kept by their TEXELS (thin strands fall between vertices)
import scipy.sparse as sp
n=len(bv); q0=q; used=np.unique(q0); remap=-np.ones(n,int); remap[used]=np.arange(len(used))
cv_=bv[used]+bN[used]*A['cap_off']; cn=bN[used]; cq=remap[q0]
for _ in range(int(A['sub'])):   # flat subdivision: smaller cells hug the drawn strands, so little transparent cap is left over the skin
    e=np.concatenate([cq[:,[0,1]],cq[:,[1,2]],cq[:,[2,3]],cq[:,[3,0]]]); es=np.sort(e,1); ue,inv=np.unique(es,axis=0,return_inverse=True); nq=len(cq); nv0=len(cv_)
    mid=nv0+inv.reshape(4,nq).T; cen=nv0+len(ue)+np.arange(nq)
    cv_=np.concatenate([cv_,cv_[ue].mean(1),cv_[cq].mean(1)]); cn=np.concatenate([cn,cn[ue].mean(1),cn[cq].mean(1)]); cn/=np.linalg.norm(cn,axis=1,keepdims=True)
    cq=np.concatenate([np.stack([cq[:,0],mid[:,0],cen,mid[:,3]],1),np.stack([mid[:,0],cq[:,1],mid[:,1],cen],1),np.stack([cen,mid[:,1],cq[:,2],mid[:,2]],1),np.stack([mid[:,3],cen,mid[:,2],cq[:,3]],1)])
log('cap candidate cells',len(cq)); cT=np.concatenate([cq[:,[0,1,2]],cq[:,[0,2,3]]]); tq=np.r_[np.arange(len(cq)),np.arange(len(cq))]
th,uv2=cyl(cv_); cUV2=uv2[cT].copy(); thT=th[cT]
seam=(thT.max(1)-thT.min(1))>np.pi
for i in np.nonzero(seam)[0]: cUV2[i,thT[i]<0,0]+=1.0
pos=np.zeros((TH,TW,3),np.float32); nrm=np.zeros((TH,TW,3),np.float32); cov=np.zeros((TH,TW),bool); fidm=np.full((TH,TW),-1,np.int32)
for i in range(len(cT)):
    for sh in ((0,-1) if cUV2[i,:,0].max()>1 else (0,)):
        uvp=np.stack([(cUV2[i,:,0]+sh)*TW-0.5,(1-cUV2[i,:,1])*TH-0.5],1); mn=np.floor(uvp.min(0)).astype(int)-1; mx=np.ceil(uvp.max(0)).astype(int)+1
        x0,y0_=max(mn[0],0),max(mn[1],0); x1,y1=min(mx[0],TW-1),min(mx[1],TH-1)
        if x1<x0 or y1<y0_: continue
        a_,b_,c_=uvp; den=(b_[1]-c_[1])*(a_[0]-c_[0])+(c_[0]-b_[0])*(a_[1]-c_[1])
        if abs(den)<1e-12: continue
        xs,ys=np.meshgrid(np.arange(x0,x1+1)+0.0,np.arange(y0_,y1+1)+0.0)
        w0=((b_[1]-c_[1])*(xs-c_[0])+(c_[0]-b_[0])*(ys-c_[1]))/den; w1=((c_[1]-a_[1])*(xs-c_[0])+(a_[0]-c_[0])*(ys-c_[1]))/den; w2=1-w0-w1
        inside=(w0>=0)&(w1>=0)&(w2>=0); m=((w0>=-0.35)&(w1>=-0.35)&(w2>=-0.35)&~cov[y0_:y1+1,x0:x1+1])|inside; Wb=np.stack([w0,w1,w2],-1)[m]
        pos[y0_:y1+1,x0:x1+1][m]=Wb@cv_[cT[i]]; nrm[y0_:y1+1,x0:x1+1][m]=Wb@cn[cT[i]]; cov[y0_:y1+1,x0:x1+1][m]=True; fidm[y0_:y1+1,x0:x1+1][inside]=tq[i]
ys,xs=np.nonzero(cov); Nn=nrm[ys,xs]; Nn/=np.maximum(np.linalg.norm(Nn,axis=1,keepdims=True),1e-9)
al=np.zeros((TH,TW),np.float32); al[ys,xs]=alpha_at(pos[ys,xs].astype(np.float64),Nn.astype(np.float64))
al=np.where(cov,cv2.GaussianBlur(al*cov,(0,0),A['blur'])/np.maximum(cv2.GaussianBlur(cov.astype(np.float32),(0,0),A['blur']),1e-6),0) if A['blur']>0 else al
qmax=np.zeros(len(cq)); qmin=np.ones(len(cq)); mm=fidm>=0; np.maximum.at(qmax,fidm[mm],al[mm]); np.minimum.at(qmin,fidm[mm],al[mm])
keep=qmax>0.3
# above the ears only a band next to the hairline is kept (the crown is under the shell); below ear-top level everything with hair is kept
E=np.concatenate([cq[:,[0,1]],cq[:,[1,2]],cq[:,[2,3]],cq[:,[3,0]]]); nc=len(cv_); Adj=sp.coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(nc,nc)).tocsr()
near=np.zeros(nc,bool); near[cq[qmin<0.98]]=True
for i in range(int(A['ring'])): near=near|(Adj@near>0)
keep&=near[cq].any(1)|(cv_[cq][:,:,2].mean(1)<1.50)
kt=keep[tq]; cT=cT[kt]; cUV2=cUV2[kt]; u2=np.unique(cT); r2=-np.ones(nc,int); r2[u2]=np.arange(len(u2)); cT=r2[cT]; cv_=cv_[u2]; cn=cn[u2]
log('cap verts',len(cv_),'tris',len(cT))
cUV=cUV2   # the cap's strand UV IS its alpha chart (u around the head = across the strands, v = height = along)
f=np.array([0,0.35,-1.0])[None]-cn*(cn@np.array([0,0.35,-1.0]))[:,None]; f/=np.maximum(np.linalg.norm(f,axis=1,keepdims=True),1e-9); cFlow=f*0.5+0.5
cW=np.zeros((len(cv_),hW.shape[1]),np.float32); cW[:,G.index('Head')]=1
import shell as _s
al=_s.cap_alpha_post(A,al,cov,pos,log)
tex=np.zeros((TH,TW,4),np.uint8); tex[...,:3]=255; tex[...,3]=(np.clip(al,0,1)*255).astype(np.uint8)
tex[:int(TH*(1-0.315)),:,3]=255                                 # opaque band v in [0.315, 1]: the shell's strand UVs live here
tips=_s.tips_strip(TW,int(TH*0.04)); r0=int(TH*(1-0.315)); tex[r0:r0+tips.shape[0],:,3]=tips   # v in [0.275, 0.315]: tileable strand-tip strip (root side up)
cv2.imwrite(f'{H2}/out/{TAG}_alpha.png',tex)
dbg=[]
for v in ['head_front','head_q34_l','head_profile_l']:   # debug: baked cap alpha splatted back onto the drawing (green = hair alpha, red = cap with alpha 0)
    c=C[v]; im=cv2.imread(f'{R2}/{v}.png').astype(np.float32); P_=pos[ys,xs].astype(np.float64); f_=(Nn@camdir_b(c))>0.15; p=proj(c,P_[f_]); a_=al[ys,xs][f_]
    ix=np.clip(p[:,0].round().astype(int),0,1023); iy=np.clip(p[:,1].round().astype(int),0,1023); o=np.argsort(p[:,2])
    im[iy[o],ix[o]]=im[iy[o],ix[o]]*0.35+0.65*(np.array([0,255,0])[None]*a_[o,None]+np.array([0,0,255])[None]*(1-a_[o,None]))
    dbg.append(im[150:720,200:850])
cv2.imwrite(f'{H2}/out/{TAG}_capdbg.jpg',np.hstack(dbg).astype(np.uint8)); cv2.imwrite(f'{H2}/out/{TAG}_alpha_chk.jpg',tex[...,3])
# ---- merge
nv=len(hv); V=np.concatenate([hv,cv_]); F=np.concatenate([hP,cT+nv]); UV=np.concatenate([hUV,cUV])
LN=np.concatenate([hLN,cn[cT]]); Flow=np.concatenate([hFlow,cFlow]); Wt=np.concatenate([hW,cW])
np.savez(f'{H2}/out/{TAG}_hair.npz',V=V,F=F,UV=UV,LN=LN,Flow=Flow,W=Wt,G=np.array(G))
log('total verts',len(V),'tris',len(F))
