# Blender: sample the head skin densely, label each sample hair-covered / skin from the reference turnaround (visibility-tested votes) -> field.npz
import sys; sys.path.insert(0,'/home/jade/Documents/vibesong/work/jade_r15/hair'); from geo import *
bv,bt=mesh_np(bpy.data.objects['Body']); keep=(bv[bt][:,:,2].min(1)>1.33); ht=bt[keep]
T=bvh(bv,bt); tn=tri_normals(bv,ht)
ar=np.linalg.norm(np.cross(bv[ht[:,1]]-bv[ht[:,0]],bv[ht[:,2]]-bv[ht[:,0]]),axis=1)/2
rs=np.random.RandomState(0); N=160000; ti=rs.choice(len(ht),N,p=ar/ar.sum()); u=rs.rand(N,2); f=u.sum(1)>1; u[f]=1-u[f]
S=bv[ht[ti,0]]+(bv[ht[ti,1]]-bv[ht[ti,0]])*u[:,:1]+(bv[ht[ti,2]]-bv[ht[ti,0]])*u[:,1:]; Nn=tn[ti]
# keep only the outer skin (drop mouth interior / eye sockets: a sample whose outward ray hits the body again within 3 cm)
out=np.ones(N,bool)
for i in range(N):
    h=T.ray_cast(Vector(S[i]+Nn[i]*2e-4),Vector(Nn[i]),0.03)
    if h[0] is not None: out[i]=False
S=S[out]; Nn=Nn[out]; N=len(S); print('samples',N)
sk=np.zeros(N); hr=np.zeros(N)
for v in VIEWS:
    c=cam(v); d=camdir(c); w=Nn@d; px=proj(c,S); fm,ok=mask_at(P[v+'_face'],px); bg,_=mask_at(P[v+'_bg'],px)
    for i in np.where((w>0.2)&ok)[0]:
        if T.ray_cast(Vector(S[i]+Nn[i]*2e-4),Vector(d))[0] is not None: continue
        if fm[i]: sk[i]+=w[i]
        elif not bg[i]: hr[i]+=w[i]
lab=np.where(sk+hr<0.2,0,np.where(sk>=hr,1,2))
unk=lab==0; lab[unk]=np.where((S[unk,1]>0.0)|(S[unk,2]>1.555),2,1)
# despeckle: majority in 5 mm
kd=KDTree(N)
for i in range(N): kd.insert(Vector(S[i]),i)
kd.balance(); l2=lab.copy()
for i in range(N):
    nb=[j for _,j,_ in kd.find_range(Vector(S[i]),0.005)]; l2[i]=2 if (lab[nb]==2).mean()>0.5 else 1
np.savez(H+'/field.npz',S=S,N=Nn,lab=l2,sk=sk,hr=hr); print('hair frac',(l2==2).mean())
