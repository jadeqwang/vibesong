import sys, cv2; sys.path.insert(0,'/home/jade/Documents/vibesong/work/jade_r15/hair2'); from h2lib import *
D=np.load(H2+'/out/h4_dump.npz'); bv=D['bV']; bt0=D['bT']; bt=bt0[bv[bt0][:,:,2].min(1)>1.2]
for v in ['head_profile_l','head_front']:
    c=dict(cam(v)); 
    if 'profile' in v: c['t']=np.array([0,1.455,-0.01]); c['S']=c['S']/3
    else: c['t']=np.array([0.078,1.455,0.0]); c['S']=c['S']/3
    Z=zbuffer(c,bv,bt); gx=cv2.Sobel(Z,cv2.CV_32F,1,0,ksize=3); gy=cv2.Sobel(Z,cv2.CV_32F,0,1,ksize=3); px=c['S']/1024*8
    n=np.dstack([-gx,-gy,np.full_like(gx,px)]); n/=np.linalg.norm(n,axis=2,keepdims=True); sh=np.clip(n@np.array([0.4,-0.4,0.82]),0,1); sh[Z<-1e8]=0.3
    cv2.imwrite(f'{H2}/out/_geo_{v}.jpg',(sh*255).astype(np.uint8))
