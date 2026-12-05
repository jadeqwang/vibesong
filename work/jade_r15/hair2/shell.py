# shell edits + helpers used by build.py
import numpy as np, cv2
OPQ=(0.5,0.985)
def trim_to_hairline(A,hv,hP,bv,log):
    '''delete shell faces at the face-side rim that hang over drawn SKIN (baked alpha of the nearest scalp point < trim): the cap's drawn hairline becomes the visible edge'''
    from scipy.spatial import cKDTree
    ok=np.where(A['_ok'])[0]; d,i=cKDTree(bv[ok]).query(hv); a=A['_av'][ok[i]]
    over=(d<A['trim_gap'])&(a<A['trim'])&(hv[:,2]>1.40)
    bad=over[hP].any(1)
    # only what is connected to the open rim (flood over face adjacency from boundary faces)
    e=np.sort(np.concatenate([hP[:,[0,1]],hP[:,[1,2]],hP[:,[2,0]]]),1); key=e[:,0].astype(np.int64)*10000000+e[:,1]; u,inv,cnt=np.unique(key,return_inverse=True,return_counts=True)
    fid=np.tile(np.arange(len(hP)),3); bnd=np.zeros(len(hP),bool); bnd[fid[cnt[inv]==1]]=True
    import scipy.sparse as sp, scipy.sparse.csgraph as cg
    o=np.argsort(inv,kind='stable'); f_s=fid[o]; k_s=inv[o]; pair=np.nonzero(k_s[1:]==k_s[:-1])[0]; a_,b_=f_s[pair],f_s[pair+1]; m=bad[a_]&bad[b_]
    G=sp.coo_matrix((np.ones(m.sum()),(a_[m],b_[m])),shape=(len(hP),len(hP))); nc,lab=cg.connected_components(G,directed=False)
    good=np.unique(lab[bad&bnd]); kill=bad&np.isin(lab,good)
    log('shell trim: over-skin faces',int(bad.sum()),'removed (rim-connected)',int(kill.sum()))
    return ~kill
def run(A,hv,hP,hUV,hLN,hFlow,hW,bv,bt,log):
    if A['sc_it']>0: hv=sculpt(A,hv,hP,bv,bt,A['_bN'],log)
    # loose bits: tiny disconnected shell components, and the shard locks in front of the neck at the collar
    import scipy.sparse as sp, scipy.sparse.csgraph as cg
    G=sp.coo_matrix((np.ones(len(hP)*3),(np.r_[hP[:,0],hP[:,1],hP[:,2]],np.r_[hP[:,1],hP[:,2],hP[:,0]])),shape=(len(hv),len(hv))); nc,lab=cg.connected_components(G,directed=False)
    cnt=np.bincount(lab[hP[:,0]],minlength=nc); c=hv[hP].mean(1); small=cnt[lab[hP[:,0]]]<A['min_comp']; neck=(c[:,1]<0.005)&(c[:,2]<1.395)&(c[:,2]>1.30)&(np.abs(c[:,0])<0.075)
    k=~(small|neck); log('shell cleanup: components',nc,'small-component tris',int(small.sum()),'front-of-neck tris',int((neck&~small).sum())); hP=hP[k]; hUV=hUV[k]; hLN=hLN[k]
    if A['trim']>0:
        k=trim_to_hairline(A,hv,hP,bv,log); hP=hP[k]; hUV=hUV[k]; hLN=hLN[k]
    hUV=hUV.copy(); log('shell uv v range',hUV[...,1].min(),hUV[...,1].max()); hUV[...,1]+=0.322-hUV[...,1].min()+0.003   # into the opaque band
    assert hUV[...,1].max()<0.999
    return hv,hP,hUV,hLN,hFlow,hW
def cap_alpha_post(A,al,cov,pos,log):
    # fill texels outside the chart with the nearest covered value (bilinear / mip bleed)
    from scipy.ndimage import distance_transform_edt as edt
    idx=edt(~cov,return_distances=False,return_indices=True); return al[idx[0],idx[1]]
def tips_strip(w,h):
    """tileable strip of tapering strand tips: alpha 1 at the top row (root side, v high) -> separate tips at the bottom"""
    rs=np.random.RandomState(3); a=np.zeros((h,w),np.float32); x=np.arange(w)
    for k in range(260):
        cx=rs.rand()*w; wd=2.0+rs.rand()*5.0; ln=(0.35+0.65*rs.rand()**0.7)*h; d=np.minimum(np.abs(x-cx),w-np.abs(x-cx))
        ys=np.arange(h)[:,None]; t=np.clip(ys/ln,0,1); half=wd*(1-t**1.5)+0.3; a=np.maximum(a,np.clip((half-d[None])/1.2+0.5,0,1)*(ys<ln))
    a=np.maximum(a,np.clip(1-np.arange(h)[:,None]/(0.22*h),0,1))
    return (a*255).astype(np.uint8)

# ---------------------------------------------------------------- silhouette sculpt
def sculpt(A,hv,hP,bv,bt,bN,log):
    """Reshape the shell towards the drawn silhouettes of the 5 views (rows above the collar): silhouette vertices get an in-image-plane target
    (nearest point of the drawn outline), the offsets are spread over the whole shell as a smooth field (Laplace solve), a few damped passes.
    Vertices never end closer than 4 mm to the head."""
    import sys, os, cv2, hashlib; from h2lib import cam, proj, zbuffer, R2, H2, V5
    sys.path.insert(0,'/home/jade/Documents/vibesong/work/jade_r15/metric'); from refprep import masks
    from scipy.ndimage import distance_transform_edt as edt, gaussian_filter, map_coordinates
    import scipy.sparse as sp, scipy.sparse.linalg as spl
    from scipy.spatial import cKDTree
    key=hashlib.md5(repr((A['sc_it'],A['sc_step'],A['sc_lam'],A['sc_max'],A['sc_ymax'],A['sc_fx'],A['sc_wp'],A.get('sc_v',0),len(hv))).encode()).hexdigest()[:10]; cf=f'{H2}/out/_sculpt_{key}.npy'
    if os.path.exists(cf): log('sculpt: cached',cf); return np.load(cf)
    n=len(hv); e=np.unique(np.sort(np.concatenate([hP[:,[0,1]],hP[:,[1,2]],hP[:,[2,0]]]),1),axis=0)
    Wm=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr(); L=sp.diags(np.asarray(Wm.sum(1)).ravel())-Wm
    bth=bt[bv[bt][:,:,2].min(1)>1.20]; kb=cKDTree(bv); ymax=int(A['sc_ymax'])
    ref={}; C={}; Zb={}
    for v in V5:
        im=cv2.imread(f'{R2}/{v}.png'); Rm=~masks(im)['bg']; sd=edt(~Rm)-edt(Rm); sd=gaussian_filter(sd,1.5); gy,gx=np.gradient(sd); ref[v]=(sd,gx,gy); C[v]=cam(v); Zb[v]=zbuffer(C[v],bv,bth)>-1e8
    V=hv.copy()
    for it in range(int(A['sc_it'])):
        T=np.zeros((n,3)); Wc=np.zeros(n); err=[]
        for v in V5:
            c=C[v]; M=(zbuffer(c,V,hP)>-1e8)|Zb[v]; din=edt(M); p=proj(c,V); px=np.clip(p[:,0],0,1023); py=np.clip(p[:,1],0,1023)
            d_in=map_coordinates(din,[py,px],order=1); sil=(d_in<2.5)&(p[:,1]<ymax)&(p[:,0]>2)&(p[:,0]<1021)&(p[:,1]>2)
            if 'profile' in v: sil&=(V[:,1]>-0.03)|(np.abs(V[:,0])>A['sc_fx'])   # in front of the forehead only the side curtains follow the profile outline (not the parting)
            wv=A['sc_wp'] if 'profile' in v else 1.0
            sd,gx,gy=ref[v]; s=map_coordinates(sd,[py,px],order=1); g=np.stack([map_coordinates(gx,[py,px],order=1),map_coordinates(gy,[py,px],order=1)],1); g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-6)
            mv=-np.clip(s,-A['sc_max'],A['sc_max'])[:,None]*g                     # pixels, image plane (x right, y down)
            d3=(mv[:,:1]*c['r'][None]-mv[:,1:]*c['u'][None])*c['S']/1024           # godot coords
            d3=np.stack([d3[:,0],-d3[:,2],d3[:,1]],1)                              # -> blender
            T[sil]+=d3[sil]*wv; Wc[sil]+=wv; err.append(float(np.abs(s[sil]).mean()))
        con=Wc>0; T[con]/=Wc[con,None]; lam=A['sc_lam']
        Aa=(L+sp.diags(con*lam+1e-6)).tocsc(); lu=spl.splu(Aa); Dp=np.stack([lu.solve(con*lam*T[:,k]) for k in range(3)],1)
        V=V+A['sc_step']*Dp
        d,i=kb.query(V); close=d<0.004; out=(V-bv[i]); nrm=bN[i]; pen=((out*nrm).sum(1)<0.004)&(d<0.02)   # keep 4 mm off the skin
        V[pen]+=nrm[pen]*(0.004-(out[pen]*nrm[pen]).sum(1))[:,None]
        log(f'sculpt it {it}: silhouette verts {int(con.sum())}, mean |outline error| px per view {np.round(err,2)}, max move {np.abs(V-hv).max()*1000:.1f} mm')
    np.save(cf,V); return V
