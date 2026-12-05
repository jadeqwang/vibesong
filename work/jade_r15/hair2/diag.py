import sys, cv2, time; sys.path.insert(0,'/home/jade/Documents/vibesong/work/jade_r15/hair2'); from h2lib import *
D=np.load(H2+'/out/h4_dump.npz'); bv=D['bV']; bt0=D['bT']; bN=D['bN']; bt=bt0[bv[bt0][:,:,2].min(1)>1.2]

side=np.where((np.abs(bv[:,0])>0.04)&(bv[:,2]>1.38)&(bv[:,2]<1.54)&(bv[:,1]>-0.05)&(bv[:,1]<0.10))[0]
sdf,_=raycast(bv[side]-bN[side]*5e-4,-bN[side],bv,bt)

thin=np.zeros(len(bv),bool); thin[side[sdf<0.009]]=True; print('thin',thin.sum())
ear=np.zeros(len(bv),bool); H={}
for s,nm in ((1,'l'),(-1,'r')):
    P=bv[thin&(bv[:,0]*s>0)][:,1:3].astype(np.float32); hull=cv2.convexHull(P); H[nm]=hull[:,0]
    for i in side:
        if bv[i,0]*s>0.05 and cv2.pointPolygonTest(hull,(float(bv[i,1]),float(bv[i,2])),False)>=0: ear[i]=True
    print(nm,'hull y',P[:,0].min(),P[:,0].max(),'z',P[:,1].min(),P[:,1].max(),'x',bv[thin&(bv[:,0]*s>0)][:,0].min()*s)
print('ear zone verts',ear.sum()); np.savez(H2+'/out/ear.npz',ear=ear,thin=thin,hull_l=H['l'],hull_r=H['r'])
for v in ['head_profile_l','head_profile_r']:
    c=cam(v); b=cv2.resize(cv2.imread(f'{H2}/out/h4_r/{v}.png'),(2048,2048)); a=cv2.resize(cv2.imread(f'{R2}/{v}.png'),(2048,2048)); p=proj(c,bv)*2; s=1 if v.endswith('_l') else -1
    for im in (a,b):
        for i in np.where(ear&(bv[:,0]*s>0))[0]: cv2.circle(im,(int(p[i,0]),int(p[i,1])),2,(0,0,255) if thin[i] else (0,255,255),-1)
    x0=840 if s>0 else 520
    cv2.imwrite(f'{H2}/out/_ear_{v}.jpg',np.hstack([a[600:1300,x0:x0+700],b[600:1300,x0:x0+700]]))
