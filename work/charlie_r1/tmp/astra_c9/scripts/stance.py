"""Fit one leg skeleton and planted sole pair against four orthographic drawings."""
from pathlib import Path
import copy, json, sys
import numpy as np
from scipy.spatial import ConvexHull
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
HERE=Path(__file__).resolve().parents[1]
C7=HERE.parent/'opus_c7'
C3=HERE.parent/'opus_c3'
sys.path.insert(0,str(C3))
import glbpose
from camlib import cam_axes
GLB=C7/'build/oc7_final.glb'
views=json.loads((C7/'build/oc7_final_views.json').read_text())
crops=[v['crop'] for v in json.loads((C3/'xcc_cam2.json').read_text())]
seg=np.load(C3/'seg_body_turn.npz')['cls']
ref=[seg[:,a:b] for a,b in crops]
sides=['Right','Left']
meshes=['boots_work','suit04_jeans','suit04_tee','CharlieCap']
data=glbpose.load(str(GLB),meshes=meshes)
P={k:data['meshes'][k][0] for k in meshes}
jp=glbpose.joint_pos(data,{})
def rot(e):
    return glbpose._rot(e)
def euler(m):
    y,x,z=Rotation.from_matrix(m).as_euler('YXZ',degrees=True)
    return [x,y,z]
def compact(pr):
    ix,inv=np.unique(pr['F'],return_inverse=True)
    return dict(V=pr['V'][ix],F=inv.reshape(-1,3),J=pr['J'][ix],W=pr['W'][ix])
P={k:compact(p) for k,p in P.items()}
def bend(p,s):
    h,k,a=[p[s+n] for n in ('UpLeg','Leg','Foot')]
    return np.degrees(np.arccos(np.clip((k-h)@(a-k)/np.linalg.norm(k-h)/np.linalg.norm(a-k),-1,1)))
def proj(v,cam):
    x,y=cam_axes(cam['yaw'],cam['pitch'],cam['roll'])
    rel=v-np.array(cam['target'])
    if 'ortho' in cam:
        scale=cam['res'][1]/cam['ortho']
    else:
        depth=cam['dist']-rel@np.cross(x,y)
        scale=(cam['res'][1]/(2*np.tan(np.radians(cam['fov']/2))*depth))[...,None]
    return rel@np.stack([x,-y],1)*scale+(np.array(cam['res'])-1)/2
def warp(y,short):
    # Lift both boots rigidly. Change segment lengths only between ankle/knee/hip.
    return short[0]*.001*np.clip((.812-y)/(.812-.445),0,1)+short[1]*.001*np.clip((.445-y)/(.445-.153),0,1)
def stance(x):
    # thigh pitch, spread, yaw; knee local flex; foot rigid pitch/roll/yaw in world.
    pose={}
    for i,s in enumerate(sides):
        a,b,c,k,fp,fr,fy=x[i*7:i*7+7]
        pose[s+'UpLeg']=[a,c,b]
        pose[s+'Leg']=[k,0,0]
        pose[s+'Foot']=euler((rot(pose[s+'UpLeg'])@rot(pose[s+'Leg'])).T@rot([fp,fy,fr]))
    return pose
def cam_for(i,x):
    s=copy.deepcopy(views[i]);yaw,pitch,roll,ortho,dx,dy=x[16+i*6:22+i*6]
    s.update(yaw=yaw,pitch=pitch,roll=roll,ortho=ortho)
    ex,ey=cam_axes(yaw,pitch,roll)
    s['target']=(np.array(views[i]['target'])+ortho/1024*(ex*dx-ey*dy)).tolist()
    return s
inds={}
for m in meshes[:2]:
    p=P[m]
    for i,s in enumerate(sides):
        v=p['V'];sgn=i*2-1
        f=p['F'][(v[p['F'],0].mean(1)*sgn)>0]
        edges=np.unique(np.sort(f[:,[0,1,1,2,2,0]].reshape(-1,2),axis=1),axis=0)
        inds[m,i]=np.unique(f),edges
# Precompute LBS per joint for just two skinned, partially articulated garments.
weights={}
for m in meshes[:2]:
    p=P[m]
    weights[m]=[(j,*np.where(p['J']==j)) for j in np.unique(p['J'])]
def skin(x,pose):
    of=x[14:16]; G={}
    for j,n in enumerate(data['jnames']):
        parent=data['jparent'][j]
        if parent>=0 and parent not in G: continue
        base=G.get(parent,np.eye(4))
        if n in pose:
            o=jp[n].copy();o[1]+=warp(o[1],of);r=rot(pose[n]);q=np.eye(4);q[:3,:3]=r;q[:3,3]=o-r@o
            base=base@q
        G[j]=base
    # Joint list in this rig is child-first in places. Resolve in tree order.
    def chain(j):
        if j in G:return G[j]
        par=data['jparent'][j];base=chain(par) if par>=0 else np.eye(4)
        n=data['jnames'][j]
        if n in pose:
            o=jp[n].copy();o[1]+=warp(o[1],of);r=rot(pose[n]);q=np.eye(4);q[:3,:3]=r;q[:3,3]=o-r@o;base=base@q
        G[j]=base;return base
    out={}
    for m in meshes[:2]:
        p=P[m];v=p['V'].copy();v[:,1]+=warp(v[:,1],of);dst=np.zeros_like(v)
        for j,ids,ch in weights[m]:
            ids0=p['W'][ids,ch]>0;ii=ids[ids0];w=p['W'][ii,ch[ids0],None];g=chain(j)
            dst[ii]+=w*(v[ii]@g[:3,:3].T+g[:3,3])
        out[m]=dst
    return out
upper=[]
for sh in views[:4]:
    r=glbpose.posed(data,sh['pose'],['suit04_tee','CharlieCap'])
    upper.append({n:v[np.unique(f)] for n,mat,v,f in r})
def spans(mask):
    ids=np.flatnonzero(mask)
    return [(a[0],a[-1]) for a in np.split(ids,np.where(np.diff(ids)>1)[0]+1) if len(a)>=7]
def edge_at(v,e,rows):
    l,r=v[e[:,0]],v[e[:,1]];lo=np.minimum(l[:,1],r[:,1]);hi=np.maximum(l[:,1],r[:,1])
    out=[]
    for y in rows:
        k=(lo<=y)&(hi>y)
        if not np.any(k):out.append([v[:,0].min(),v[:,0].max()]);continue
        p=l[k];d=r[k]-p;xx=p[:,0]+(y-p[:,1])*d[:,0]/d[:,1];out.append([xx.min(),xx.max()])
    return np.array(out)
rows=[620,660,700,740,780,820,852]
angles=np.deg2rad([0,20,45,70,90,110,135,160,180])
dirs=np.array([np.cos(angles),np.sin(angles)]).T
def support(v):
    return (v@dirs.T).max(0)
def reference(i):
    a=ref[i]; b=a==4; yy,xx=np.where(b)
    import cv2
    _,lab,st,_=cv2.connectedComponentsWithStats(b.astype('uint8'))
    ids=sorted([i for i in range(1,len(st)) if st[i,4]>350],key=lambda v:st[v,0])
    boots=[support(np.stack(np.where(lab==j)[::-1],1)) for j in ids]
    ed=np.array([np.array(spans(a[y]==3)).ravel() for y in rows])
    cap=np.array(np.where((a==5)&(np.indices(a.shape)[0]<195))[::-1]).T
    # First broad, reliably segmented cap row instead of button or isolated hair.
    capbox=[cap[:,0].min(),cap[:,0].max(),cap[:,1].min()]
    tee=a==2; mid=np.median(np.where(tee[460])[0]);xs=np.arange(int(mid-15),int(mid+16));ty=np.median([np.flatnonzero(tee[460:525,j])[-1]+460 for j in xs if tee[460:525,j].any()])
    return boots,ed,capbox,ty
refs=[reference(i) for i in range(4)]
def block(i,x,v,cam):
    boot=v['boots_work'];jeans=v['suit04_jeans']
    bv=proj(boot,cam);jv=proj(jeans,cam)
    ix=[inds['boots_work',k][0] for k in range(2)];si=sorted(range(2),key=lambda k:bv[ix[k],0].mean())
    sup=[support(bv[ix[k]]) for k in si];target,ed,capbox,hem=refs[i]
    if len(target)==1:sup=[np.max(sup,0)]
    berrors=(np.array(sup)-target)
    ee=np.array([edge_at(jv,inds['suit04_jeans',k][1],rows) for k in si])
    if ed.shape[1]==2:ee=np.stack([ee[:,:,0].min(0),ee[:,:,1].max(0)],1)
    else:ee=ee.transpose(1,0,2).reshape(-1,4)
    ce=proj(upper[i]['CharlieCap'],cam); cb=[ce[:,0].min(),ce[:,0].max(),ce[:,1].min()]
    te=proj(upper[i]['suit04_tee'],cam)
    # Anchor shirt and head, retaining genuine residuals of oc7 against the drawing.
    te0=proj(upper[i]['suit04_tee'],views[i]);anchor=abs(P['suit04_tee']['V'][:,0])<.14
    tmed=lambda z:np.median(z[(z[:,1]>np.percentile(z[:,1],82))],0)
    torso=(te.mean(0)-te0.mean(0))
    return np.r_[berrors.ravel(),(ee-ed).ravel()*.8,(np.array(cb)-capbox)*1.45,(np.percentile(te[:,1],98)-hem)*1.45,torso*.95]
def initialize():
    x=[-1,3,0,-4,5,0,-7, -1,-3,0,-4,5,0,7, 0,0]
    for sh in views[:4]:x += [sh['yaw'],sh['pitch'],sh['roll'],sh['ortho'],0,0]
    return np.array(x,dtype=float)
def residual(x,detail=False):
    pose=stance(x);v=skin(x,pose)
    errs=[block(i,x,v,cam_for(i,x)) for i in range(4)]
    b=v['boots_work'];levels=[];angles=[]
    for k,s in enumerate(sides):
        idx=inds['boots_work',k][0];verts=b[idx];z=P['boots_work']['V'][idx,2]
        heel=verts[z<-.025,1].min();ball=verts[(z>.08)&(z<.16),1].min()
        levels.append(min(heel,ball));angles.append(heel-ball)
    if detail:return errs,levels,angles
    # Both heels and forefeet bear weight, with the same floor for left and right.
    regular=np.r_[np.array(angles)*1600,(levels[0]-levels[1])*2000,x[14:16]*.32,np.array(levels)*850,x[[2,9]]*.35,x[[5,12]]*.4]
    for i in range(4):
        y,p,r,o,dx,dy=x[16+6*i:22+6*i]
        regular=np.r_[regular,(y-views[i]['yaw'])*.62,(p-views[i]['pitch'])*.66,r*1.7,dx*.16,dy*.12]
    return np.concatenate(errs+[regular])
if __name__=='__main__':
    x=initialize()
    lo=[-12,-6,-12,-6,-2,-9,-30]*2+[-22,-22]
    hi=[12,6,12,-2,15,9,30]*2+[30,30]
    for i in range(4):
        y=views[i]['yaw'];lo.extend([y-13,-12,-2,1.84,-25,-25]);hi.extend([y+13,15,2,2.08,25,25])
    for i in range(4):
        sh=views[i]; js=glbpose.joint_pos(data,sh['pose']);print(i,'oc7',[(round(bend(js,s),2),round(js[s+'Foot'][1],3),proj(js[s+'Leg'],sh).round(1).tolist()) for s in sides],flush=True)
        print('drawing cap,tee hem',refs[i][2:], 'knees ref edges',refs[i][1][2])
    if len(sys.argv)>1:x=np.loadtxt(sys.argv[1])
    print('initial rmse per view',[np.mean(e**2)**.5 for e in residual(x,True)[0]],flush=True)
    # Differentiate in absolute units including symmetric zero angles and camera targets.
    def jac(x):
        r=residual(x);arr=[];steps=np.array([.02]*16+([.02,.02,.01,.00015,.05,.05]*4))
        for k,h in enumerate(steps):
            v=x.copy();v[k]+=h;arr.append((residual(v)-r)/h)
        return np.array(arr).T
    opt=least_squares(residual,x,bounds=(lo,hi),jac=jac,loss='soft_l1',f_scale=4,max_nfev=50,ftol=.00009,verbose=2)
    x=opt.x;np.savetxt(HERE/'build/ac9x_fit.txt',x)
    print('result',x,'rmse/floor',[round(np.mean(e**2)**.5,2) for e in residual(x,True)[0]],residual(x,True)[1:],flush=True)
