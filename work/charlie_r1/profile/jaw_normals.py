"""Solve small normal rotations for the under-jaw plane from five calibrated views, retaining skin grain."""
from probe import *
tag=sys.argv[1];data=np.load(root/f'build/{tag}_base.npz')
P=data['Body/V'];T=data['Body/tri'];LV=data['Body/loop_v'];TL=data['Body/tri_loop'];L=data['Body/loop_n']
def unit(n):return n/np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-8)
N=np.zeros_like(P);np.add.at(N,LV,L);N=unit(N)
A=unit(np.cross(np.repeat([[0,1,0]],len(P),axis=0),N));B=np.cross(N,A)
sh=np.array(json.load(open(root/f'build/{tag}_look.json'))['paint']['sh']).mean(1)
def response(n):
    x,y,z=n.T;return np.log(np.maximum(.30,np.c_[np.ones(len(n)),y,z,x,x*y,y*z,3*z*z-1,x*z,x*x-y*y]@sh))
X=np.zeros((len(P),3,3));rhs=np.zeros((len(P),3));count=np.zeros(len(P))
def ramp(x):x=np.clip(x,0,1);return x*x*(3-2*x)
x,h,z=P.T
zone=ramp((1.444-h)/.015)*ramp((h-1.307)/.018)*ramp((z+.038)/.028)
zone*=1-ramp((h-1.398)/.014)*ramp((z-.060)/.025)
zone*=ramp((.094-abs(x))/.015)
for s in shots[:5]:
    view=s['name'];q=project(s,P);dep,idx,b=render(q,T)
    mask=(idx>=0)&(data['Body/tri_mat'][idx]==0)&(zone[T[idx]].max(2)>.01)
    for ob in ['CharlieCurls','CharlieCap']:
        od,*_=render(project(s,data[ob+'/V']),data[ob+'/tri']);mask&=dep>=od-.0002
    ren=cv2.imread(str(root/f'metric/out/{tag}/{view}.png'));rf=cv2.imread(str(ref/(view+'.png')))
    for col in [rf,ren]:
        bb,gg,rr=col.astype(int).transpose(2,0,1)
        mask&=cv2.erode(((rr>109)&(rr-gg>15)&(rr-bb>30)).astype('uint8'),np.ones((11,11),'uint8'))>0
    yy,xx=np.where(mask)
    # Average observations over the small triangle neighborhood without fitting individual texels.
    grey=lambda im:cv2.GaussianBlur(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype('float32'),(0,0),3)[yy,xx]
    obs=np.clip(2.15*np.log((grey(rf)+3)/(grey(ren)+3)),-.65,.65)
    j=idx[yy,xx];bc=np.c_[1-b[yy,xx].sum(1),b[yy,xx]]
    J=(project(s,np.eye(3))-project(s,np.zeros((3,3))))*np.array([s['ortho']/1024,-s['ortho']/1024,1])
    norm=N@J;p0=response(norm)
    grads=np.c_[(response(unit(norm+.035*A@J))-p0)/.035,(response(unit(norm+.035*B@J))-p0)/.035,np.ones(len(P))]
    for k in range(3):
        vi=T[j,k];wt=bc[:,k]*(1.5 if 'profile' not in view else 1)*np.clip(norm[vi,2]+.10,.12,1)
        np.add.at(count,vi,wt)
        np.add.at(rhs,vi,wt[:,None]*obs[:,None]*grads[vi])
        np.add.at(X,vi,wt[:,None,None]*grads[vi,:,None]*grads[vi,None,:])
X+=np.maximum(3,count)[:,None,None]*np.diag([.055,.055,.034])[None]
ans=np.linalg.solve(X,rhs[:,:,None])[:,:,0]
delta=A*ans[:,0,None]+B*ans[:,1,None];amp=np.linalg.norm(delta,axis=1)
delta*=((np.minimum(1,.26/np.maximum(amp,1e-7)))*zone)[:,None]
edges=np.unique(np.sort(T[:,[0,1,1,2,2,0]].reshape(-1,2),axis=1),axis=0)
for _ in range(2):
    neigh=np.zeros_like(delta);div=np.zeros(len(P))
    for aa,bb in [edges.T,edges.T[::-1]]:
        ww=np.clip((N[aa]*N[bb]).sum(1),0,1)**3;np.add.at(neigh,aa,ww[:,None]*delta[bb]);np.add.at(div,aa,ww)
    delta=.55*delta+.45*neigh/np.maximum(1,div[:,None])
out=unit(L+delta[LV]);np.save(root/'profile/jaw_norm.npy',out)
print('solved normals',int((amp*zone>.025).sum()),'of',len(P))
