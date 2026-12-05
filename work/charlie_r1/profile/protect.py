from probe import *
from scipy.interpolate import PchipInterpolator
D=np.load(root/'profile/jaw_delta.npy')
x,y,z=v.T
def ramp(a):
    a=np.clip(a,0,1);return a*a*(3-2*a)
# Preserve the whole lip complex, front-facing chin pad and both primary cheek margins.
mouth=ramp((y-1.387)/.015)*ramp((z-.044)/.029)
front=ramp((z-.071)/.025)
D*=((1-mouth)*(1-.83*front))[:,None]
D[:,1]*=(1-.8*ramp((abs(x)-.028)/.025))
# Smooth the anterior neck into the collar in depth. A fit limited to the crop springs back below its last sample.
mix=ramp((1.352-y)/.017)
leading=PchipInterpolator([1.22,1.26,1.28,1.30,1.317,1.33,1.345,1.365],[-.002,-.008,-.012,-.011,-.003,.006,.024,.043],extrapolate=True)(np.clip(y,1.22,1.365))
support=ramp((z-leading+.042)/.045)*(1-ramp((abs(x)-.020)/.057))
shift=PchipInterpolator([1.22,1.264,1.293,1.316,1.332,1.348,1.365],[0,.004,.019,.024,.017,.005,0],extrapolate=True)(np.clip(y,1.22,1.365))
D[:,2]=D[:,2]*(1-mix)+mix*support*shift
D[:,1]*=(1-mix)
D*=ramp((.110-abs(x))/.025)[:,None]
np.save(root/'profile/jaw_protected.npy',D)
diagnostic('protected',v+D)
# Preserve the ear's measured outer silhouette in each release view. Permit differential movement only in the pinna interior.
E=np.load(root/'profile/ear_delta.npy')
protect=np.ones(len(v));T=d['Body/tri'];ear=d['Body/w_ears']>.1
for s in shots[:5]:
    q=project(s,v);_,idx,_=render(q,T)
    visible=ear[T[idx]].mean(2)>.5 if False else (ear[T[idx]].mean(-1)>.5)&(idx>=0)
    dist=cv2.distanceTransform(visible.astype('uint8'),cv2.DIST_L2,5)
    px=np.clip(q[:,:2].round().astype(int),0,1023)
    sidecam=(v[:,0]*np.sin(np.deg2rad(s['yaw']))>=0)
    for sign in [-1,1]:
        sel=ear&(v[:,0]*sign>0)&sidecam
        amt=dist[px[sel,1],px[sel,0]]
        # Self-occluded points do not define the visible ear edge.
        weight=ramp((amt-1)/7)
        protect[sel]=np.minimum(protect[sel],np.where(amt>0,weight,1))
np.save(root/'profile/ear_inner.npy',E*protect[:,None])
