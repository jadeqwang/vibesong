"""Project the r10d voxel paint edits (canon fixes: no back stripe, single chest dot, left-only sleeve patch, eye whites,
strand, brows) back onto Jade's r9 Hunyuan texture. Only texels whose surface point maps to a voxel that r10d CHANGED vs the raw
voxelisation (gen3d/jp_mv4j_s7_520/vox_520.npz) are repainted. Pencil zone excluded (pencils are rebuilt as geometry).
usage: python -I texfix_jade.py raw.glb out_texture.png"""
import sys, numpy as np, trimesh
from PIL import Image
R='/home/jade/Documents/vibesong/engine/out/review/chars3d_r7/'
raw=np.load(R+'gen3d/jp_mv4j_s7_520/vox_520.npz'); new=np.load(R+'r10/jade/vox/r10d_520_rawgrid.npz')
vs=float(new['voxel_size']); org=new['origin']
occ=new['occ']; ch=occ & (raw['occ']) & (np.abs(new['rgb'].astype(int)-raw['rgb'].astype(int)).max(-1)>12)
X,Y,Z=occ.shape; yy=np.arange(Y)[None,:,None]; zz=np.arange(Z)[None,None,:]
ch &= ~((yy>=480)&(zz<=50))
print('changed voxels', ch.sum())
# dilate by 2
chd=ch.copy()
for _ in range(2):
    c2=chd.copy()
    for ax in range(3):
        for s in (1,-1): c2|=np.roll(chd,s,axis=ax)
    chd=c2
sc=trimesh.load(sys.argv[1]); geo=list(sc.geometry.values())[0]
M=sc.graph.get(sc.graph.nodes_geometry[0])[0]
V=trimesh.transformations.transform_points(geo.vertices,M); F=geo.faces; UV=geo.visual.uv
mat=geo.visual.material
img=np.array(mat.baseColorTexture.convert('RGB')) if getattr(mat,'baseColorTexture',None) is not None else np.array(mat.image.convert('RGB'))
TH,TW=img.shape[:2]; out=img.copy()
mn,mx=V.min(0),V.max(0); off=np.array([0.5*(mn[0]+mx[0]),mn[1],0.5*(mn[2]+mx[2])])
def idx(P): return np.floor((P-off-org)/vs).astype(int)
cen=V[F].mean(1); ci=np.clip(idx(cen),0,np.array([X-1,Y-1,Z-1]))
sel=np.where(chd[ci[:,0],ci[:,1],ci[:,2]])[0]
print('faces', len(sel), 'of', len(F))
# neighbour offsets sorted by distance for nearest occupied voxel lookup
offs=np.array([(a,b,c) for a in range(-2,3) for b in range(-2,3) for c in range(-2,3)]); offs=offs[np.argsort((offs**2).sum(1))]
RGBN=new['rgb']
PX=[]; PP=[]
for f in sel:
    t=UV[F[f]]*[TW,TH]; t[:,1]=TH-t[:,1]   # uv -> pixel (v flipped)
    x0,y0=np.floor(t.min(0)).astype(int); x1,y1=np.ceil(t.max(0)).astype(int)
    xs,ys=np.meshgrid(np.arange(x0,x1+1)+0.5,np.arange(y0,y1+1)+0.5); p=np.stack([xs.ravel(),ys.ravel()],1)
    a,b,c=t; T=np.array([b-a,c-a]).T
    if abs(np.linalg.det(T))<1e-12: continue
    l=np.linalg.solve(T,(p-a).T).T; w=np.c_[1-l.sum(1),l]
    ok=(w>=-0.02).all(1)
    if not ok.any(): continue
    PX.append(p[ok].astype(int)); PP.append(w[ok]@V[F[f]])
PX=np.concatenate(PX); PP=np.concatenate(PP)
ok=(PX[:,0]>=0)&(PX[:,0]<TW)&(PX[:,1]>=0)&(PX[:,1]<TH); PX=PX[ok]; PP=PP[ok]
I=idx(PP); done=np.zeros(len(I),bool); hitch=np.zeros(len(I),bool); col=np.zeros((len(I),3),np.uint8)
for o in offs:
    q=I+o; inb=(q>=0).all(1)&(q[:,0]<X)&(q[:,1]<Y)&(q[:,2]<Z)&~done
    qq=q[inb]; oc=occ[qq[:,0],qq[:,1],qq[:,2]]
    ids=np.where(inb)[0][oc]; qq=qq[oc]
    done[ids]=True; c_=ch[qq[:,0],qq[:,1],qq[:,2]]; hitch[ids[c_]]=True; col[ids[c_]]=RGBN[qq[c_,0],qq[c_,1],qq[c_,2]]
out[PX[hitch,1],PX[hitch,0]]=col[hitch]
print('texels', len(PX), 'repainted', hitch.sum())
Image.fromarray(out).save(sys.argv[2])
