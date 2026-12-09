"""Fit smooth shared torso displacement in bind space to native turnaround contours."""
import ctypes
import json
import sys
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import least_squares
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'opus_c3'))
import glbpose
from ac_measure import masks
from camlib import cam_axes
from male.xcc_glb import GLB

OP=Path('../opus_c3')
ROOT=Path(__file__).resolve().parent
SHOTS=json.loads((OP/'tmp/all8boot.json').read_text())[:4]
def ease(a,b,v):
    t=np.clip((v-a)/(b-a),0,1)
    return t*t*(3-2*t)
def normals(v,f):
    _,w=np.unique(np.round(v,6),axis=0,return_inverse=True); w=w.ravel()
    n=np.zeros((w.max()+1,3))
    tri=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    for ix in range(3):np.add.at(n,w[f[:,ix]],tri)
    n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-14)
    return n[w]
def raster(coords,f,h,w):
    coords=np.ascontiguousarray(coords,np.float32);f=np.ascontiguousarray(f,np.int32)
    t=np.full((h,w),-1,np.int32); bary=np.zeros((h,w,3),np.float32);z=np.full((h,w),-1e9,np.float32)
    ctypes.CDLL(str((OP/'ac_raster.so').resolve())).raster(w,h,len(f),*[s.ctypes.data_as(ctypes.c_void_p) for s in (coords,f,t,bary,z)])
    return t,bary,z
def projected(p,mesh,shot,S):
    w,h=shot['res'];ex,ey=cam_axes(*(shot[k] for k in ('yaw','pitch','roll')));s=h/shot['ortho'];ez=np.cross(ex,ey)
    m=np.einsum('nk,nkij->nij',mesh['W'],S[mesh['J']]);pose=np.einsum('nij,nj->ni',m[:,:3,:3],p)+m[:,:3,3]-shot['target']
    return np.stack([pose@ex*s+(w-1)/2,-pose@ey*s+(h-1)/2,pose@ez],1)
def rear_weight(v):
    x,y,z=v.T
    return ease(.006,.083,-z)*(1-ease(.14,.208,abs(x)))
def rear(v,vals):
    knots=np.array([.48,.53,.59,.67,.75,.81,.85,.90,.95,1.,1.06,1.12])
    return rear_weight(v)*PchipInterpolator(knots,vals,extrapolate=False)(np.clip(v[:,1],knots[0],knots[-1]))
def azimuth(v):
    return np.arctan2(v[:,0],v[:,2]+.006)
NANG=30
def angval(v,vals):
    u=azimuth(v)*NANG/(2*np.pi);l=np.floor(u).astype(int);t=u-l
    return vals[l%NANG]*(1-t)+vals[(l+1)%NANG]*t
def lower_hem(v):
    return 1-ease(.822,.888,v[:,1])
def field(v,params,which):
    d=np.zeros_like(v)
    if which=='seat':
        d[:,2]=rear(v,params)
    else:
        d[:,1]=angval(v,params)*lower_hem(v)
    return d
def fit():
    D=glbpose.load(str(OP/'build/oc02.glb'),meshes=['suit04_tee','suit04_jeans'])
    rear_design=[];hem_design=[]
    for i,sh in enumerate(SHOTS):
        S=glbpose.bone_mats(D,sh['pose']); w,h=sh['res']
        m=masks(i,OP/'r_oc02id');dr=masks(i)
        for name,cl in [('suit04_tee',2),('suit04_jeans',3)]:
            mesh=D['meshes'][name][0];v=mesh['V'];f=mesh['F'];q=projected(v,mesh,sh,S);t,bary,z=raster(q,f,h,w)
            if i==2:
                for y in range(328,654,2):
                    if (y<490)!=(cl==2) or 485<=y<=503:continue
                    r,c=np.where(m[y]==cl)[0],np.where(dr[y]==cl)[0];x=np.where(t[y]>=0)[0]
                    if not (r.size and c.size and x.size):continue
                    xx=x[-1];p=bary[y,xx]@v[f[t[y,xx]]]
                    if abs(xx-r[-1])>4:continue
                    rear_design.append((p,float((r[-1]-c[-1])*sh['ortho']/h)))
            if cl!=2:continue
            for x in range(8,w-8,2):
                rr=np.flatnonzero(m[463:519,x]==cl)+463;dd=np.flatnonzero(dr[463:516,x]==cl)+463
                # Choose the tee's continuous span from above, to exclude denim pocket creases in the drawing segmentation.
                def bottom(a):
                    for part in np.split(a,np.where(np.diff(a)>1)[0]+1):
                        if len(part)>12 and part[0]<=475:return part[-1]
                    return -1
                before=bottom(rr);goal=bottom(dd)
                if goal<490 or before<485 or goal==515:continue
                # Raster ID labels the foreground shirt, so screen hem may also be denim occlusion.
                if t[before,x]<0:
                    hits=np.flatnonzero(t[before-3:before+4,x]>=0)
                    if not len(hits):continue
                    py=before-3+hits[-1]
                else:py=before
                p=bary[py,x]@v[f[t[py,x]]]
                if p[1]>.84:continue
                hem_design.append((i,x,p,float((before-goal)*sh['ortho']/h)))
    P=np.stack([p for p,_ in rear_design]);y=np.array([a for _,a in rear_design])
    def loss(z):
        vals=np.r_[0,z,0]
        return np.r_[(rear(P,vals)-y)*1000,np.diff(vals,2)*1250]
    sr=least_squares(loss,np.zeros(10),loss='soft_l1',f_scale=2).x
    pp=np.stack([p for _,_,p,_ in hem_design]);gg=np.array([g for _,_,_,g in hem_design]);ii=np.array([i for i,_,_,_ in hem_design])
    ww=np.array([1.25,1.3,.66,.95])[ii]
    # Smooth the adjustment around the closed hem while preserving the existing knit/cuff shape.
    def hem_loss(z):
        return np.r_[(angval(pp,z)*lower_hem(pp)-gg)*1000*ww,(np.roll(z,1)+np.roll(z,-1)-2*z)*1600,z*200]
    hr=least_squares(hem_loss,np.zeros(NANG),loss='soft_l1',f_scale=2.2).x
    for i in range(4):
        d=gg[ii==i];pred=angval(pp[ii==i],hr)*lower_hem(pp[ii==i]);print(i,'median abs error mm',round(np.median(abs(d))*1000,2),round(np.median(abs(d-pred))*1000,2))
    params=dict(seat=np.r_[0,sr,0].round(6).tolist(),hem=hr.round(6).tolist())
    print(params);(ROOT/'params.json').write_text(json.dumps(params,indent=2)+'\n')
def build(which,src,dst):
    b=GLB(src);params=np.array(json.loads((ROOT/'params.json').read_text())[which])
    names=['suit04_tee'] if which=='hem' else ['CharlieBody','suit04_tee','suit04_jeans']
    for me in b.J['meshes']:
        if me['name'] not in names:continue
        groups={}
        for p in me['primitives']:
            a=p['attributes'];groups.setdefault((a['POSITION'],a['NORMAL']),[]).append(b.get(p['indices']).reshape(-1,3))
        for (position,normal),fs in groups.items():
            v=b.get(position);f=np.vstack(fs);d=field(v,params,which);new=(v+d).astype(v.dtype)
            touched=(new!=v).any(1)
            if not touched.any():continue
            n=b.get(normal);delta=normals(new.astype(float),f)-normals(v.astype(float),f)
            involved=np.linalg.norm(delta,axis=1)>1e-8
            n1=n[involved]+delta[involved];n[involved]=n1/np.maximum(1e-8,np.linalg.norm(n1,axis=1,keepdims=True))
            b.put(position,new);b.put(normal,n)
            print(me['name'],position,'changed',int(touched.sum()),'peak mm',round(float(abs(d).max()*1000),1),flush=True)
    b.save(dst)
if __name__=='__main__':
    if sys.argv[1]=='fit':fit()
    else:build(*sys.argv[1:4])
