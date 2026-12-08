"""Outer pocket strap sewn to both pocket faces, bridging the space between them.
The strip wraps obliquely over the widest part of each pocket, exposing an edge from the back."""
import numpy as np,cv2,sys,json
OUT=sys.argv[1]
PK=json.loads(sys.argv[2]) if len(sys.argv)>2 else {}
# taut bridge between calf-pocket top and thigh-pocket bottom (+.028 onto the thigh pocket), as in aj12 (.340/.494)
BLO,BHI=PK.get('bridge',(.340,.494))
from scipy.spatial import cKDTree
G=np.load(OUT+'_pants.npz');legs=G['V'].reshape(2,300,161,3);Ws=G['W'].reshape(2,300,161,-1)
vs=[];fs=[];ws=[];uvs=[]
N=512;Y,X=np.mgrid[:1024,:N];x=(X-N/2)/N*.037;z=.580-(Y+.5)/1024*.310
T=np.full((1024,N,3),[45,116,221],np.float32)
T[z>.542]=[42,36,33]
T[abs(x)>.0145]=[53,61,75]
T[(abs(abs(x)-.0124)<.00065)&(np.sin(z*1600)>-.25)]=[111,147,178]
T*= (1+.017*np.sin(z*3500)+.012*np.cos(x*2900))[...,None]
def step(x):
    x=np.clip(x,0,1);return x*x*(3-2*x)
def line(x,w):return np.exp(-np.minimum(abs(x)/w,12)**2)
def rounded(x,z,w,h,r):
    dx=abs(x)-w+r;dy=abs(z)-h+r
    return r-np.hypot(np.maximum(dx,0),np.maximum(dy,0))-np.minimum(np.maximum(dx,dy),0)
def buckle(x,z):
    outer=rounded(x,z-.489,.0185,.0155,.004)
    aperture=rounded(x,z-.489,.0128,.0095,.002)
    return outer,aperture,np.maximum(np.minimum(outer,-aperture),np.minimum(outer,.0022-abs(z-.489)))
outer,inner,frame=buckle(x,z)
T[outer>0]=[62,60,57];T[frame>0]=[31,30,29]
T+=line(outer-.002,.0012)[...,None]*37+line(inner,.001)[...,None]*20
r=np.hypot(x,z-.560);T[r<.0048]=[41,40,38];T+=line(r-.0036,.00065)[...,None]*51
cv2.imwrite(OUT+'_webbing.png',np.clip(T,0,255).astype('uint8'))
for i,side in enumerate((1,-1)):
    V=legs[i]; P=V.reshape(-1,3); W=Ws[i].reshape(len(P),-1)
    th=np.arange(161)/160*2*np.pi; th=(th+np.pi)%(2*np.pi)-np.pi
    col=np.abs(th)<1.05
    samples=V[:,col].reshape(-1,3)
    tree=cKDTree(samples[:,1:]); attach=cKDTree(P)
    zz,xx=np.meshgrid(np.linspace(.270,.580,158),np.linspace(-1,1,19),indexing='ij')
    bw=.016+.0025*step((.017-abs(zz-.489))/.003)
    # At the upper and lower ends the webbing lies almost flat; across the span it turns out from the leg.
    span=step((zz-.270)/.018)*step((.580-zz)/.040)
    tilt=.19+.44*span
    yy=-.054+.012*(zz-.425)+xx*bw*np.sqrt(1-tilt*tilt)
    _,nn=tree.query(np.c_[yy.ravel(),zz.ravel()],k=8)
    surf=np.median(samples[nn,0]*side,1).reshape(xx.shape)
    # Widthwise support line clears the pocket fold, both edges and the surface between them.
    track=np.max(surf-xx*bw*tilt,axis=1); raw=track.copy()
    from scipy.ndimage import gaussian_filter1d
    # A taut bridge spans the gap between the pocket faces. Keep the rail
    # monotone so a flap cannot make an outward hook in the hanging ribbon.
    track=np.maximum.accumulate(track[::-1])[::-1]
    track=gaussian_filter1d(track,6,mode='nearest')
    lo=np.searchsorted(zz[:,0],BLO);hi=np.searchsorted(zz[:,0],BHI)
    track[lo:hi]=np.linspace(track[lo],track[hi],hi-lo,endpoint=False)
    if PK.get('clear',0):
        # Flat oj_pk pockets no longer hold the bridge off the leg: keep the ribbon above the cloth everywhere.
        from scipy.ndimage import maximum_filter1d
        env=gaussian_filter1d(maximum_filter1d(raw,int(PK.get('envw',25)),mode='nearest'),PK.get('envs',8),mode='nearest')
        track=np.maximum(track,env+PK['clear'])
        track=np.maximum(track,raw+PK['clear']*.6)
    frame=buckle(xx*bw,zz)[2]
    height=.0018+.0016*span+xx*bw*tilt+.0035*step(frame/.0015)
    top=np.stack([side*(track[:,None]+height),yy,zz],-1)
    bottom=top.copy();bottom[...,0]-=side*.0024
    # Matching vertices on the pocket supply interpolated skin weights along the entire strap.
    p=top.reshape(-1,3); dist,idx=attach.query(p,k=6)
    coeff=1/(dist+.002)**2;coeff/=coeff.sum(1,keepdims=True)
    Wt=(W[idx]*coeff[...,None]).sum(1)
    nx=xx.shape[1]; idx=np.arange(len(p)).reshape(xx.shape);off=len(p);ox=sum(map(len,vs))
    q0,q1,q2,q3=idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]
    ff=np.r_[np.stack([q0,q1,q2],-1).reshape(-1,3),np.stack([q0,q2,q3],-1).reshape(-1,3)]
    bottomfaces=ff[:,::-1]+off
    perimeter=np.r_[idx[0],idx[1:,-1],idx[-1,-2::-1],idx[-2:0:-1,0]]
    nxt=np.roll(perimeter,-1)
    wall=np.r_[np.c_[perimeter,perimeter+off,nxt],np.c_[nxt,perimeter+off,nxt+off]]
    ff=np.r_[ff,bottomfaces,wall]
    if side<0:ff=ff[:,::-1]
    tex=np.stack([.5+xx*bw/.037,(zz-.270)/.31],-1).reshape(-1,2)
    uvs.append(np.vstack([tex,tex])[ff]);fs.append(ff+ox)
    vs.append(np.vstack([p,bottom.reshape(-1,3)]));ws.append(np.vstack([Wt,Wt]))
np.savez(OUT+'_webbing.npz',V=np.vstack(vs),F=np.vstack(fs),UV=np.vstack(uvs),W=np.vstack(ws),names=G['names'])
