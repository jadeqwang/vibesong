from lib import *
d=np.load('orig.npz'); bv=d['Body_v']; bt=d['Body_t']; hv=d['JadeHair_v']
def vnormals(v,t):
    n=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); vn=np.zeros_like(v)
    for i in range(3): np.add.at(vn,t[:,i],n)
    return vn/np.maximum(np.linalg.norm(vn,axis=1,keepdims=True),1e-12)
bn=vnormals(bv,bt)
def zbuf(c,v,t,res=1024):
    p=proj(c,v,res); zb=np.full((res,res),-1e9,np.float32)
    order=np.argsort(p[t][:,:,2].mean(1))
    for i in order:
        cv2.fillConvexPoly(zb,np.round(p[t[i],:2]).astype(np.int32),float(p[t[i],2].max()))
    return p,zb
sk=np.zeros(len(bv)); hr=np.zeros(len(bv)); tiles=[]
for v in V5:
    c=cam(SH[v]); m=ref_masks(v); p,zb=zbuf(c,bv,bt)
    ix=np.clip(np.round(p[:,0]).astype(int),0,1023); iy=np.clip(np.round(p[:,1]).astype(int),0,1023)
    w=bn@unproj_dir(c); vis=(p[:,2]>zb[iy,ix]-0.004)&(w>0.3)&(bv[:,2]>1.36)
    sk+=np.where(vis&m['face'][iy,ix],w,0); hr+=np.where(vis&m['other'][iy,ix],w,0)
    # check overlay: hair verts on current render
    im=cv2.imread(f'{W}/metric/out/f6/{v}.png'); ph=proj(c,hv)
    for x,y in ph[::7,:2].astype(int):
        if 0<=x<1024 and 0<=y<1024: im[y,x]=(0,255,0)
    tiles.append(cv2.resize(im,(512,512)))
cv2.imwrite('chk_proj.jpg',np.hstack(tiles))
lab=np.where(sk+hr<0.3,0,np.where(sk>=hr,1,2))  # 0 unknown 1 skin 2 hair
np.savez('vote.npz',lab=lab,sk=sk,hr=hr,bn=bn)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(1,3,figsize=(30,11)); m=bv[:,2]>1.36
for a,(i,j,s) in zip(ax,((0,2,bv[:,1]<0.0),(1,2,bv[:,0]>0),(1,2,bv[:,0]<0))):
    mm=m&s; a.scatter(bv[mm,i],bv[mm,j],c=np.array(['gray','orange','k'])[lab[mm]],s=6); a.set_aspect('equal'); a.grid(alpha=.3)
plt.tight_layout(); plt.savefig('vote.png',dpi=45)
