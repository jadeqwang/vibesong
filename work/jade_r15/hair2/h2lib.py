# hair2 shared helpers (pure numpy/cv2; importable from Blender python too)
import numpy as np, json, os
W='/home/jade/Documents/vibesong/work/jade_r15'; H2=W+'/hair2'; R2='/home/jade/Documents/vibesong/assets/concepts/jade_turn_r2'
V5=['head_front','head_q34_l','head_q34_r','head_profile_l','head_profile_r']
SH={s['name']:s for s in json.load(open(W+'/build/h4_shots.json'))}
def cam(sh):
    if isinstance(sh,str): sh=SH[sh]
    y=np.radians(sh['yaw']); p=np.radians(sh.get('pitch',0)); d=np.array([np.sin(y)*np.cos(p),np.sin(p),np.cos(y)*np.cos(p)])
    up=np.array([0,1.,0]); r=np.cross(up,d); r/=np.linalg.norm(r); u=np.cross(d,r)
    a=np.radians(sh.get('roll',0)); r2=r*np.cos(a)+u*np.sin(a); u2=-r*np.sin(a)+u*np.cos(a)
    return dict(t=np.array(sh['target']),r=r2,u=u2,d=d,S=sh['ortho'])
def b2g(v): v=np.asarray(v); return np.stack([v[...,0],v[...,2],-v[...,1]],-1)
def g2b(v): v=np.asarray(v); return np.stack([v[...,0],-v[...,2],v[...,1]],-1)
def proj(c,vb,res=1024):   # blender coords -> px,py,depth(+ = toward camera)
    g=b2g(vb)-c['t']; return np.stack([res/2+g@c['r']/c['S']*res, res/2-g@c['u']/c['S']*res, g@c['d']],-1)
def unproj(c,px,py,depth=0.0,res=1024):  # pixel (+depth along view dir) -> blender coords
    g=c['t']+np.outer((np.asarray(px,float)-res/2)*c['S']/res,c['r'])-np.outer((np.asarray(py,float)-res/2)*c['S']/res,c['u'])+np.outer(np.broadcast_to(depth,np.shape(px)).astype(float),c['d'])
    return g2b(g)
def camdir_b(c): return g2b(c['d'])
# zoom regions: centre in Godot coords (x, y up, z front), views
ZOOM=4
REG={'pear':([0,1.455,-0.010],['head_profile_l','head_profile_r']),
     'ptemple':([0,1.535,0.020],['head_profile_l','head_profile_r']),
     'pneck':([0,1.375,-0.030],['head_profile_l','head_profile_r']),
     'ear':([-0.078,1.455,0.0],['head_front','head_q34_r']),
     'ear2':([0.078,1.455,0.0],['head_front','head_q34_l']),
     'hairline':([-0.045,1.545,0.07],['head_front','head_q34_l','head_q34_r']),
     'hairline2':([0.045,1.545,0.07],['head_front','head_q34_l','head_q34_r'])}
def zbuffer(c,V,T,res=1024,want_id=False):
    """numpy z-buffer of triangles (blender coords) in camera c. returns depth (res,res) float32 (-1e9 = empty; bigger = nearer) [, tri id]"""
    p=proj(c,V,res); Z=np.full((res,res),-1e9,np.float32); I=np.full((res,res),-1,np.int32)
    P=p[T]; mn=np.floor(P[:,:,:2].min(1)).astype(int); mx=np.ceil(P[:,:,:2].max(1)).astype(int)
    ok=(mx[:,0]>=0)&(mx[:,1]>=0)&(mn[:,0]<res)&(mn[:,1]<res)
    for i in np.nonzero(ok)[0]:
        x0,y0=max(mn[i,0],0),max(mn[i,1],0); x1,y1=min(mx[i,0],res-1),min(mx[i,1],res-1)
        if x1<x0 or y1<y0: continue
        a,b,cc=P[i]; den=(b[1]-cc[1])*(a[0]-cc[0])+(cc[0]-b[0])*(a[1]-cc[1])
        if abs(den)<1e-12: continue
        xs,ys=np.meshgrid(np.arange(x0,x1+1)+0.0,np.arange(y0,y1+1)+0.0)
        w0=((b[1]-cc[1])*(xs-cc[0])+(cc[0]-b[0])*(ys-cc[1]))/den; w1=((cc[1]-a[1])*(xs-cc[0])+(a[0]-cc[0])*(ys-cc[1]))/den; w2=1-w0-w1
        z=w0*a[2]+w1*b[2]+w2*cc[2]; m=(w0>=-1e-4)&(w1>=-1e-4)&(w2>=-1e-4)&(z>Z[y0:y1+1,x0:x1+1])
        Z[y0:y1+1,x0:x1+1][m]=z[m]
        if want_id: I[y0:y1+1,x0:x1+1][m]=i
    return (Z,I) if want_id else Z
def raycast(O,Dr,V,T,chunk=400):
    """brute-force Moeller-Trumbore. O,Dr (n,3); returns nearest hit distance (inf = none) and tri index"""
    a=V[T[:,0]]; e1=V[T[:,1]]-a; e2=V[T[:,2]]-a; out=np.full(len(O),np.inf); idx=np.full(len(O),-1)
    for s in range(0,len(O),chunk):
        o=O[s:s+chunk,None]; d=Dr[s:s+chunk,None]; h=np.cross(d,e2[None]); det=(e1[None]*h).sum(-1); inv=1/np.where(np.abs(det)<1e-12,1e-12,det)
        sv=o-a[None]; u=(sv*h).sum(-1)*inv; q=np.cross(sv,e1[None]); v=(d*q).sum(-1)*inv; t=(e2[None]*q).sum(-1)*inv
        ok=(np.abs(det)>1e-12)&(u>=0)&(v>=0)&(u+v<=1)&(t>1e-6); t=np.where(ok,t,np.inf); k=t.argmin(1); out[s:s+chunk]=t[np.arange(len(k)),k]; idx[s:s+chunk]=np.where(np.isfinite(out[s:s+chunk]),k,-1)
    return out,idx
