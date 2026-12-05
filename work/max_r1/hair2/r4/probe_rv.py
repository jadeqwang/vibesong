# r4/probe_rv.py FIELDS.npz : per-view hull exit radius (what each drawing's silhouette allows) along the midline (sagittal) and coronal arcs, vs the built Rout
import sys; sys.path.insert(0,'/home/jade/Documents/vibesong/work/max_r1/hair2'); from lib import *
F=np.load(sys.argv[1]); rs=F['rs']; D=F['D']; Rout=F['Rout']; NT,NF=rs.shape
C=np.array([0.0,-0.015,1.50]); MK=np.load(HD+'/out/refmask.npz')
steps=np.arange(-0.004,0.12,0.001); pts=C+D[:,:,None,:]*(rs[:,:,None]+steps[None,None,:])[...,None]
RV={}
for v in VALL:
    c=cam(v); p=proj(c,pts); x=np.clip(np.round(p[...,0]).astype(int),0,1023); y=np.clip(np.round(p[...,1]).astype(int),0,1023)
    iv=MK[f'{v}_sil'][y,x]; fo=np.argmax(~iv,axis=2); fo[iv.all(2)]=len(steps)-1; RV[v]=rs+steps[np.maximum(fo-1,0)]
def arc(name,cond):
    print('==',name,'(cm above scalp: per view allowed / built)')
    print('elev  '+' '.join(f'{v[5:13]:>9s}' for v in VALL)+'     built')
    for i in range(NT):
        js=[j for j in range(NF) if cond(D[i,j])]
        if not js: continue
        j=js[0]; d=D[i,j]
        if d[2]<0.0: continue
        el=np.degrees(np.arcsin(d[2]))
        print(f'{el:5.0f} y{d[1]:+.2f} '+' '.join(f'{(RV[v][i,j]-rs[i,j])*100:9.1f}' for v in VALL)+f'  {(Rout[i,j]-rs[i,j])*100:6.1f}')
# sagittal: phi such that x ~ 0 (front y<0 => phi=-90deg, back y>0 => phi=+90)
jf=np.argmin(np.abs(np.arctan2(D[0,:,1],D[0,:,0])+np.pi/2)); jb=np.argmin(np.abs(np.arctan2(D[0,:,1],D[0,:,0])-np.pi/2)); jl=np.argmin(np.abs(np.arctan2(D[0,:,1],D[0,:,0])))
for nm,j in (('front (-y)',jf),('back (+y)',jb),('side +x',jl)):
    print('==',nm); print('elev  '+' '.join(f'{v[5:13]:>9s}' for v in VALL)+'  built')
    for i in range(NT-1,-1,-4):
        d=D[i,j]
        if d[2]<-0.5: continue
        print(f'{np.degrees(np.arcsin(d[2])):5.0f} '+' '.join(f'{(RV[v][i,j]-rs[i,j])*100:9.1f}' for v in VALL)+f'  {(Rout[i,j]-rs[i,j])*100:6.1f}')
