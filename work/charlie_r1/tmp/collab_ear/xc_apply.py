"""tmp/collab_ear/xc_apply.py IN.glb OUT.glb [key=val ...]   (COLLAB ears, Charlie; texture-only ear-junction fixes, no geometry, re-appliable to a later pin)
S1 heal  : h02 head texture under each lobe (3D box from the lobe join: dy [-50,+3] mm, dz [-32,+14] mm, feather 6 mm): outlier-rejecting low-pass
           (texels >thr luma away from a 25 mm median are ignored) + clipped fine grain. Removes necksmooth block edges (R) and hair painted on skin (L).
S3 ovl   : profile-only overlay (JadeSkinPaint_Ovl) within 50-65 mm of the ear: close gaps < ~2*close texels (the L slot at lobe height, the strip
           between overlay and the pinna join) with the overlay's own extended colour, then feather its outer alpha edges (not at the join).
S2 join  : albedo continuity across the welded pinna/skin join: per loop vertex target t = mean of both sides, weight 1 for steps < step0 fading to 0 at step0+step1 (bigger steps are the fold's contact shadow); offsets
           decay over ds mm on h02 (and the overlay rgb) and dp mm on pin_x02.
Freckles: texels of tmp/p14f/p14f08_mask.png (dilated) are never changed in h02 and never covered by new overlay.
keys (sig/thr also per side as sig_R, sig_L, thr_R, thr_L): rad=45 s1=1 s2=1 s3=1 sig=45 thr=14 ds=3.5 dp=2.5 step0=30 step1=30 close=60 feather=48 dbg=PREFIX"""
import sys,json,struct,cv2,numpy as np
sys.path.insert(0,'/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_ear'); sys.path.insert(0,'/home/jade/Documents/vibesong/work/charlie_r1/tmp/p13m'); sys.path.insert(0,'/home/jade/Documents/vibesong/work/charlie_r1/tmp/p15')
from topo import *
from posmap import posmap
from atlas import img
from lib import zbuf
import glbtex
src,dst=sys.argv[1:3]; o=dict(a.split('=') for a in sys.argv[3:]); g=lambda k,d: float(o.get(k,d))
gs=lambda k,side,d: float(o.get(f'{k}_{side}',o.get(k,d)))   # per-side override, e.g. sig_R=45 sig_L=22
def ss(t): t=np.clip(t,0,1); return t*t*(3-2*t)
def nconv(f,valid,sg):
    v=valid.astype(np.float32); num=cv2.GaussianBlur(f*v[...,None],(0,0),sg); den=cv2.GaussianBlur(v,(0,0),sg)[...,None]; return num/np.maximum(den,1e-4),den[...,0]
j,b,_=load(src); T=img(j,b,mat='JadeSkinPaint').astype(np.float32); O=img(j,b,mat='JadeSkinPaint_Ovl').astype(np.float32); Pn=img(j,b,mat='JadeSkinPaint_Pinna').astype(np.float32)
T0=T.copy(); O0=O.copy(); Pn0=Pn.copy()
fm=cv2.imread('/home/jade/Documents/vibesong/work/charlie_r1/tmp/p14f/p14f08_mask.png',0)>0
frk=cv2.dilate(fm.astype(np.uint8),np.ones((13,13),np.uint8))>0; keep=1-cv2.GaussianBlur(frk.astype(np.float32),(0,0),3).clip(0,1); keep[frk]=0
PR=prims(j); pp=PR['JadeSkinPaint_Pinna']; Pp=acc(j,b,pp['attributes']['POSITION']); Up=acc(j,b,pp['attributes']['TEXCOORD_0']); Ip=acc(j,b,pp['indices']).reshape(-1,3).astype(int)
log={}
for side in 'RL':
    sg=-1 if side=='R' else 1; m=posmap(j,b,side); x0,y0,x1,y1=m['box']; P=m['P']; ok=m['ok']; lobe=m['lobe']; dl=m['dloop']; L=m['loop']; sl=(slice(y0,y1),slice(x0,x1))
    kp=keep[sl]*ok
    # ---- S1
    if g('s1',1):
        c=T[sl]; dy=(P[...,1]-lobe[1])*1e3; dz=(P[...,2]-lobe[2])*1e3; F=6.
        w=ss((dy+50+F)/F)*ss((3+F-dy)/F)*ss((dz+32+F)/F)*ss((14+F-dz)/F)*kp*(1-ss((np.linalg.norm(P-lobe,axis=2)*1e3-g('rad',45))/10))*g('s1',1)   # rad: stay near the lobe (xc04 also touched the under-jaw)
        filled,_=nconv(c,ok,6); filled=np.where(ok[...,None],c,filled)
        lum=cv2.cvtColor(filled.clip(0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY); sm=cv2.resize(lum,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA)
        med=cv2.resize(cv2.medianBlur(sm,101),(lum.shape[1],lum.shape[0]),interpolation=cv2.INTER_LINEAR).astype(np.float32)
        outl=np.abs(cv2.GaussianBlur(lum.astype(np.float32),(0,0),2)-med)>gs('thr',side,14); outl=cv2.dilate(outl.astype(np.uint8),np.ones((15,15),np.uint8))>0
        low,den=nconv(c,ok&~outl,gs('sig',side,45)); low2,den2=nconv(c,ok&~outl,160); low3,_=nconv(c,ok,160); q2=ss(den2/.05)[...,None]; low2=low2*q2+low3*(1-q2); q=ss(den/.3)[...,None]; low=low*q+low2*(1-q)
        grain=(c-cv2.GaussianBlur(c,(0,0),3)).clip(-5,5)*(~outl)[...,None]
        T[sl]=c*(1-w[...,None])+(low+grain)*w[...,None]; log[f'S1_{side}']=dict(texels=int((w>.05).sum()),outlier=int((outl&(w>.5)).sum()),mean_abs=float(np.abs(T[sl]-T0[sl])[w>.5].mean()))
    # ---- S3
    if g('s3',1):
        a=O[sl][...,3]/255.; bn=(a>.5)&ok; hole=~ok   # pinna hole / outside region counts as covered for closing, never written
        r=int(g('close',60)); k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
        near_hole=cv2.dilate((hole&(dl<.004)).astype(np.uint8),np.ones((3,3),np.uint8))>0   # only the pinna hole (join), not the region rim
        cl=cv2.morphologyEx((bn|near_hole).astype(np.uint8),cv2.MORPH_CLOSE,k)>0
        wR=1-ss((dl*1e3-50)/15); new=cl&~bn&ok&(~frk[sl])&(wR>0)
        ext,den=nconv(O[sl][...,:3],bn,20); new&=den>.02
        oc=O[sl]; oc[...,:3]=np.where(new[...,None],ext,oc[...,:3]); a2=np.where(new,np.maximum(a,wR),a)
        din=cv2.distanceTransform(((a2>.5)|near_hole).astype(np.uint8),cv2.DIST_L2,5); ff=ss(din/g('feather',48))
        wf=wR*ss((dl*1e3-2)/4)*ok; a3=a2*(1-wf*(1-ff)); oc[...,3]=a3*255; O[sl]=oc
        log[f'S3_{side}']=dict(filled=int(new.sum()),feathered=int((np.abs(a3-a2)>.02).sum()))
    # ---- S2
    if g('s2',1):
        pm=Pp[:,0]*sg>0; Hq,Wq=Pn.shape[:2]; pxp=np.stack([Up[:,0]*Wq,Up[:,1]*Hq],1); Tp=Ip[pm[Ip].all(1)]; q=pxp[Tp].reshape(-1,2)
        bx=(max(int(q[:,0].min())-2,0),max(int(q[:,1].min())-2,0),min(int(q[:,0].max())+3,Wq),min(int(q[:,1].max())+3,Hq))
        ib,bc,_=zbuf(pxp,np.zeros(len(pxp)),Tp,bx); okp=ib>=0; PP=(Pp[Tp[ib.clip(0)]]*bc[...,None]).sum(2); slp=(slice(bx[1],bx[3]),slice(bx[0],bx[2]))
        lt=cKDTree(L); dlp,_=lt.query(PP.reshape(-1,3)); dlp=dlp.reshape(okp.shape)
        def nearcol(img3,pos,valid,rad=.001):
            ys,xs=np.nonzero(valid); t=cKDTree(pos[ys,xs]); out=np.full((len(L),3),np.nan)
            for i,v in enumerate(L):
                idx=t.query_ball_point(v,rad)
                if not idx: d,k=t.query(v); idx=[k] if d<3*rad else []
                if idx: out[i]=img3[ys[idx],xs[idx]].mean(0)
            return out
        cs=nearcol(T[sl][...,:3],P,ok&(dl<.0015)); cp=nearcol(Pn[slp][...,:3],PP,okp&(dlp<.0015)); a=O[sl][...,3]/255.
        co=nearcol(O[sl][...,:3],P,ok&(dl<.002)&(a>.8),rad=.0015)
        d=np.linalg.norm(L[:,None]-L[None],axis=2); Wm=np.exp(-.5*(d/.0015)**2)
        def smooth(v):
            okv=~np.isnan(v[:,0]); return (Wm[:,okv]@v[okv])/Wm[:,okv].sum(1,keepdims=True)
        cs=smooth(cs); cp=smooth(cp); stp=np.abs(cs-cp).mean(1,keepdims=True); wg=1-ss((stp-g('step0',30))/g('step1',30)); t=(cs+cp)/2; dsk=(t-cs)*wg; dpn=(t-cp)*wg   # big steps = contact shadow in the fold: left alone (xc02 lesson: pulling skin to the dark fold smeared the L ear front, q34_l +.006)
        hasov=~np.isnan(co[:,0]); dov=np.where(hasov[:,None],t-np.nan_to_num(co),0); dov*=wg*(1-ss((np.abs(dov).mean(1,keepdims=True)-30)/30))
        def apply(imgc,pos,valid,dist,delta,D,wext=None):
            ys,xs=np.nonzero(valid&(dist<D)); dd,kk=lt.query(pos[ys,xs],k=3); wk=1/np.maximum(dd,1e-5)**2; wk/=wk.sum(1,keepdims=True)
            off=(delta[kk]*wk[...,None]).sum(1)*((1-dist[ys,xs]/D)**2)[:,None]
            if wext is not None: off*=wext[ys,xs][:,None]
            imgc[ys,xs,:3]=(imgc[ys,xs,:3]+off); return len(ys),float(np.abs(off).mean())
        r1=apply(T[sl],P,ok,dl,dsk,g('ds',3.5)*1e-3,kp); r2=apply(Pn[slp],PP,okp,dlp,dpn,g('dp',2.5)*1e-3)
        r3=apply(O[sl],P,ok&(a>0),dl,dov,g('ds',3.5)*1e-3) if hasov.any() else (0,0)
        log[f'S2_{side}']=dict(step_before=np.abs(cs-cp).mean(0).round(1).tolist(),skin=r1,pinna=r2,ovl=r3,loop_ovl=int(hasov.sum()))
T=T.clip(0,255).astype(np.uint8); O=O.clip(0,255).astype(np.uint8); Pn=Pn.clip(0,255).astype(np.uint8)
assert (T[fm]==T0.astype(np.uint8)[fm]).all(), 'freckle texels changed'
log['changed']=dict(h02=int((T!=T0).any(2).sum()),ovl=int((O!=O0).any(2).sum()),pinna=int((Pn!=Pn0).any(2).sum()),freckle_texels_changed=0)
import tempfile,os
td=tempfile.mkdtemp(dir='/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_ear'); sw=[]
for mat,im,old in (('JadeSkinPaint',T,T0),('JadeSkinPaint_Ovl',O,O0),('JadeSkinPaint_Pinna',Pn,Pn0)):
    if (im!=old).any():
        p=f'{td}/{mat}.png'; cv2.imwrite(p,im); sw.append((mat,p))
        if 'dbg' in o: cv2.imwrite(f"{o['dbg']}_{mat}.png",im)
jb,bb=glbtex.load(src)
for mat,p in sw:
    data=open(p,'rb').read()
    while len(bb)%4: bb+=b'\0'
    jb['bufferViews'].append({'buffer':0,'byteOffset':len(bb),'byteLength':len(data)}); bb+=data
    jb['images'].append({'bufferView':len(jb['bufferViews'])-1,'mimeType':'image/png','name':mat+'_swap'})
    _,mm=glbtex.imgof(jb,mat); t=dict(jb['textures'][mm['pbrMetallicRoughness']['baseColorTexture']['index']]); t['source']=len(jb['images'])-1
    jb['textures'].append(t); mm['pbrMetallicRoughness']['baseColorTexture']['index']=len(jb['textures'])-1
    os.remove(p)
os.rmdir(td); glbtex.save(dst,jb,bb); print(json.dumps(log,indent=1))
