"""Paint the remodelled pinna on continuous per-quad UVs using registered skin-only ear observations."""
from probe import *
from scipy.ndimage import distance_transform_edt,gaussian_filter
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
import struct
tag=sys.argv[1];z=np.load(root/f'build/{tag}_base.npz')
V=z['Body/V'];T=z['Body/tri'];tl=z['Body/tri_loop'];poly=z['Body/tri_poly'];ear=z['Body/w_ears']>.1
orig=z['Body/loop_uv'];LN=z['Body/loop_n'];LV=z['Body/loop_v']
edges=np.unique(np.sort(T[:,[0,1,1,2,2,0]].reshape(-1,2),axis=1),axis=0);g=coo_matrix((np.ones(len(edges)),edges.T),shape=(len(V),len(V))).tocsr()
dist=dijkstra(g,directed=False,indices=np.unique(edges[ear[edges[:,0]]!=ear[edges[:,1]]]),min_only=True)
keep=np.unique(poly[(ear[T].sum(1)>=2)&(z['Body/tri_mat']==0)])
# Ordered loop indices encode boundary order even for a quad tessellated on its second diagonal.
N=1024;tile=32;pad=4;newuv=orig.copy();tt=np.flatnonzero(np.isin(poly,keep));tex=np.zeros((N,N,3),'uint8')
for i,face in enumerate(keep):
    loops=np.unique(tl[poly==face]);j=i%32;k=i//32
    rect=np.array([[0,0],[1,0],[1,1],[0,1]],float)[:len(loops)]
    newuv[loops]=(rect*(tile-2*pad-1)+[j*tile+pad+.5,k*tile+pad+.5])/N
    newuv[loops,1]=1-newuv[loops,1]
flat=newuv*np.array([N,-N])+[0,N];_,idx,b=render(np.c_[flat,np.zeros(len(flat))],tl[tt],N,N)
ys,xs=np.where(idx>=0);tr=tt[idx[ys,xs]];bc=np.c_[1-b[ys,xs].sum(1),b[ys,xs]]
interp=lambda a:(a*bc[:,:,None]).sum(1)
pos=interp(V[T[tr]]);normal=interp(LN[tl[tr]]);normal/=np.maximum(1e-8,np.linalg.norm(normal,axis=1,keepdims=True))
wzone=np.clip((dist[T[tr]]*bc).sum(1)/2.8,0,1)
uv=interp(orig[tl[tr]]);blob=(root/f'build/{tag}.glb').read_bytes();js=struct.unpack_from('<I',blob,12)[0];doc=json.loads(blob[20:20+js])
m=next(m for m in doc['materials'] if m['name']=='JadeSkinPaint');i=doc['images'][doc['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]['bufferView'];bv=doc['bufferViews'][i];start=28+js+bv.get('byteOffset',0)
old=cv2.imdecode(np.frombuffer(blob[start:start+bv['byteLength']],np.uint8),cv2.IMREAD_COLOR)
texture=old[np.clip(((1-uv[:,1])*len(old)).astype(int),0,len(old)-1),np.clip((uv[:,0]*len(old)).astype(int),0,len(old)-1)]/255.
SH=np.array(json.load(open(root/f'build/{tag}_look.json'))['paint']['sh'])
num=np.zeros_like(texture);den=np.zeros(len(num))
lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
for s in shots[:5]:
    name=s['name'];rf=cv2.imread(str(ref/(name+'.png')))
    Q=project(s,pos);J=(project(s,np.eye(3))-project(s,np.zeros((3,3))))*np.array([s['ortho']/1024,-s['ortho']/1024,1])
    px=np.clip(Q[:,:2].round().astype(int),0,1023);dep,idx,_=render(project(s,V),T)
    xn,yn,zn=(normal@J).T;light=np.c_[np.ones(len(xn)),yn,zn,xn,xn*yn,yn*zn,3*zn*zn-1,xn*zn,xn*xn-yn*yn]@SH
    weight=np.clip((zn+.05)/.7,0,1)**2*(abs(Q[:,2]-dep[px[:,1],px[:,0]])<.0025)
    for ob in ['CharlieCurls','CharlieCap']:
        od,*_=render(project(s,z[ob+'/V']),z[ob+'/tri']);weight*=od[px[:,1],px[:,0]]<Q[:,2]+.001
    # Register the drawn helix and lobule in the independently framed profile turn.
    if 'profile' in name:
        side=1 if name.endswith('_l') else -1
        picked=ear&(V[:,0]*side>0)
        q=project(s,V[picked])[:,:2];lo,hi=np.percentile(q,[1,99],axis=0)
        box=([516,372],[636,515]) if side==1 else ([384,369],[493,512])
        px=np.clip(np.rint(box[0]+(px-lo)/(hi-lo)*(np.array(box[1])-box[0])).astype(int),0,1023)
        weight*=.74
    else:weight*=2.1 if name!='head_front' else 1.3
    bgr=rf.astype('int16');bb,gg,rr=bgr.transpose(2,0,1)
    safe=cv2.erode(((rr>117)&(rr-gg>17)&(rr-bb>35)&(rr-bb<170)).astype('uint8'),np.ones((5,5),'uint8'))
    weight*=safe[px[:,1],px[:,0]]
    sample=cv2.GaussianBlur(rf,(0,0),1)[px[:,1],px[:,0]]/255.
    num+=weight[:,None]*lin(sample)/np.maximum(.35,light[:,::-1]);den+=weight
albedo=num/np.maximum(1e-7,den[:,None]);blend=(.94*wzone*np.clip(den/.4,0,1))[:,None]
albedo=lin(texture)*(1-blend)+blend*albedo
tex[ys,xs]=np.uint8(np.clip(np.where(albedo<.0031308,12.92*albedo,1.055*np.maximum(0,albedo)**(1/2.4)-.055)*255+.5,0,255))
for i in range(len(keep)):
    j,k=i%32*32,i//32*32
    sub=tex[k:k+32,j:j+32];white=sub.sum(2)==0
    if white.any() and not white.all():ii=distance_transform_edt(white,return_distances=False,return_indices=True);sub[:]=sub[tuple(ii)]
cv2.imwrite(str(root/'profile/pinna.png'),tex)
np.savez(root/'profile/pinna.npz',polys=keep,uv=newuv)
print(len(keep),'ear faces',round(float((den>.3).mean()),2),'coverage')
