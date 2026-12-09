"""Refine the four body cameras on true triangle silhouettes of the planted GLB."""
from measure import *
from scipy.optimize import minimize
import ctypes
fn=ctypes.CDLL(str(C3/'ac_raster.so')).raster
def raster(v,f,z,w,h):
    t=np.full((h,w),-1,'i');bc=np.empty((h,w,3),'f')
    fn(w,h,len(f),*[a.ctypes.data_as(ctypes.c_void_p) for a in (np.ascontiguousarray(v,'f'),f,t,bc,z)])
def camera(base,u):
    new=dict(base);new.update(yaw=base['yaw']+u[0],pitch=base['pitch']+u[1],roll=base['roll']+u[2],ortho=base['ortho']+u[3]*.01)
    ex,ey=cam_axes(new['yaw'],new['pitch'],new['roll'])
    new['target']=(np.array(base['target'])+new['ortho']/1024*(ex*u[4]-ey*u[5])).tolist()
    return new
def register(tag):
    orig=json.loads((HERE/f'build/{tag}_views.json').read_text());shs=copy.deepcopy(orig)
    d=glbpose.load(str(HERE/f'build/{tag}.glb'),meshes=meshes)
    for i in range(4):
        sh=orig[i];refi=ref[i];parts={}
        for n,mat,v,f in glbpose.posed(d,sh['pose']):
            ix,inv=np.unique(f,return_inverse=True);parts[n]=(np.ascontiguousarray(v[ix],'f'),np.ascontiguousarray(inv.reshape(-1,3),'i'))
        w,h=sh['res'];base=np.array([sh['yaw'],sh['pitch']])
        def errors(u,show=False):
            s=camera(sh,u);ex,ey=cam_axes(s['yaw'],s['pitch'],s['roll']);sc=h/s['ortho']
            m=np.stack([ex*sc,-ey*sc,np.cross(ex,ey)],1);off=np.r_[(w-1)/2,(h-1)/2,0]-np.array(s['target'])@m
            def zbuf(key,y0,y1):
                v,f=parts[key];uv=v@m+off;uv[:,1]-=y0
                z=np.full((y1-y0,w),-1e9,'f');raster(uv,f,z,w,y1-y0)
                return z
            z1=zbuf('boots_work',590,975);z2=zbuf('suit04_jeans',590,975)
            boot=(z1>-1e8)&(z1>=z2);jean=(z2>-1e8)&~boot
            r=refi[590:975];tee=zbuf('suit04_tee',210,525)>-1e8
            # Ignore arm occlusion in the shirt in profile: use exterior outline of torso and visible arm.
            rt=refi[210:525]==2;rp=(r==3)|(r==4)
            def iou(a,b):return (a&b).sum()/(a|b).sum()
            rw=refi[210:525];keep=(rw!=1); ti=iou(tee&keep,rt)
            bi=iou(boot,r==4);ji=iou(jean,r==3);ui=iou(jean|boot,rp)
            vb=parts['CharlieCap'][0]@m+off
            # Cap top, visual center, broad width: controls for frame motion and head angle.
            htar=refs[i][2];err=np.array([vb[:,0].min(),vb[:,0].max(),vb[:,1].min()])-htar
            sole=lambda b:np.where(b,np.arange(len(b))[:,None],-1).max(0)
            b1,b2=sole(boot),sole(r==4);k=(b1>=0)&(b2>=0);se=abs(b1[k]-b2[k]).mean()
            if show:return [round(float(q),3) for q in [bi,ji,ui,ti,se,*err]]
            chin=proj(np.array([.0032,1.3713,.086]),s)[1]
            # Chin is occluded in the back; use front/q34/profile only.
            chinerr=abs(chin-[215,212,208,210][i]) if i!=3 else 0
            return .28*chinerr+.85*abs(err[2])+.22*abs(err[0]+err[1])+.35*abs(s['yaw']-views[i]['yaw'])+.15*abs(s['pitch']-views[i]['pitch'])+45*(1-bi)+28*(1-ji)+15*(1-ui)+28*(1-ti)+se*.35+np.sqrt((err**2).mean())*.20+abs(s['yaw']-views[i]['yaw'])*.065+abs(s['roll'])*.11
        zero=np.zeros(6);u=zero
        bounds=[(-9,9),(-8,8),(-1.5,1.5),(-3,3),(-10,10),(-13,13)]
        def run(u):
            return minimize(errors,u,method='Powell',bounds=bounds,options={'maxiter':6,'xtol':.07,'ftol':.0001})
        # First align the sole vertically before refining rotation (prevents drifting to a pitch extremum).
        o=minimize(lambda a:errors([0,0,0,*a]),[0,0,-4.],method='Powell',bounds=bounds[3:],options={'maxiter':4,'xtol':.08})
        r=run(np.r_[0,0,0,o.x]);u=r.x if r.fun<errors(zero) else zero
        print(NAMES[i],errors(zero,True),'to',errors(u,True),'adjust',u.round(3),flush=True)
        s=camera(sh,u)
        for shot in shs:
            if int(shot['name'][-1])==i:
                shot.update({k:s[k] for k in ['yaw','pitch','roll']})
                if not shot['name'].startswith('bootclose'):shot.update({k:s[k] for k in ['target','ortho']})
        (HERE/f'build/{tag}_reg.json').write_text(json.dumps(shs,indent=1)+'\n')
if __name__=='__main__': register(sys.argv[1])
