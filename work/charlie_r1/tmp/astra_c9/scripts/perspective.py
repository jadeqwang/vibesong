"""Compare orthographic and perspective camera fits on the same posed geometry."""
from register import *
def savecam(sh,s):
    for k in ('yaw','pitch','roll','target','dist','fov'):sh[k]=s[k]
    sh.pop('ortho',None)
def solve(tag,root):
    d=glbpose.load(str(HERE/f'build/{tag}.glb'),meshes=meshes+['CharlieBody','Body'])
    shots=json.loads((HERE/f'build/{root}.json').read_text());new=copy.deepcopy(shots)
    # Work at 2/3 native resolution. Only projection changes in the search.
    for i in range(4):
        sh=shots[i];orig=views[i];w,h=sh['res'];scl=.65
        ww=int(round(w*scl));hh=int(round(h*scl)); ymin=int(210*scl);ymax=int(620*scl);yl=int(600*scl);yb=int(970*scl)
        refi=cv2.resize(ref[i],(ww,hh),interpolation=cv2.INTER_NEAREST);all_parts={}
        for n,mat,v,f in glbpose.posed(d,sh['pose']):
            if n=='CharlieBody' and mat!='JadeSkinPaint_XccArm':continue
            if n=='Body':continue
            ix,inv=np.unique(f,return_inverse=True);all_parts[n]=(np.ascontiguousarray(v[ix],'f'),np.ascontiguousarray(inv.reshape(-1,3),'i'))
        ex,ey=cam_axes(orig['yaw'],orig['pitch'],orig['roll'])
        # camera parameterization anchored on prior scale, allowing optic center to move
        def camera(u):
            yaw,pitch,roll,scale,dx,dy,invD=u
            ex,ey=cam_axes(yaw,pitch,roll);ez=np.cross(ex,ey)
            target=np.array(orig['target'])+(ex*dx-ey*dy)/520
            ort=1.94+.01*scale;dist=1/invD
            return dict(yaw=yaw,pitch=pitch,roll=roll,target=target.tolist(),dist=dist,fov=np.rad2deg(2*np.arctan(.5*ort/dist))),ort,np.stack([ex,ey,ez],axis=1)
        def errors(u,show=False):
            s,ort,mat=camera(u);t=s['target'];dist=s['dist']
            def uv(v):
                pp=(v-t)@mat;pa=hh/ort/(1-pp[:,2:3]/dist);return np.c_[ww/2-.5+pa[:,0]*pp[:,0],hh/2-.5-pa[:,0]*pp[:,1],pp[:,2]]
            def zbuf(key,ys,ye):
                v,f=all_parts[key];p=uv(v);p[:,1]-=ys
                z=np.full((ye-ys,ww),-1e9,'f');raster(p,f,z,ww,ye-ys);return z
            z1=zbuf('boots_work',yl,yb);z2=zbuf('suit04_jeans',yl,yb)
            boot=(z1>-1e8)&(z1>=z2);jean=(z2>-1e8)&~boot
            r=refi[yl:yb];za=zbuf('CharlieBody',ymin,ymax);zt=zbuf('suit04_tee',ymin,ymax);zj=zbuf('suit04_jeans',ymin,ymax)
            arm=(za>-1e8)&(za>=zt)&(za>=zj);tee=(zt>-1e8)&(zt>=za)&(zt>=zj)
            rt=refi[ymin:ymax]
            def iou(a,b):return (a&b).sum()/(a|b).sum()
            bi=iou(boot,r==4);ji=iou(jean,r==3);ti=iou(tee,rt==2);ai=iou(arm[int(100*scl):],(rt==1)[int(100*scl):])
            vb=uv(all_parts['CharlieCap'][0]);err=np.array([vb[:,0].min(),vb[:,0].max(),vb[:,1].min()])/scl-refs[i][2]
            chin=uv(np.array([[.0032,1.3713,.086]]))[0,1]/scl
            ce=chin-[215,212,208,210][i] if i<3 else 0
            hemi=np.arange(tee.shape[0])[:,None];hma=np.where(tee,hemi,-1).max(0);hmb=np.where(rt==2,hemi,-1).max(0)
            keep=(hma>170*scl)&(hmb>170*scl)&(hmb<310*scl);hem=np.median(abs(hma[keep]-hmb[keep]))/scl
            so=lambda z:np.where(z,np.arange(len(z))[:,None],-1).max(0)
            a,b=so(boot),so(r==4);k=(a>=0)&(b>=0);sole=np.mean(abs(a[k]-b[k]))/scl
            if show:return [round(float(q),2) for q in [bi,ji,ti,ai,sole,hem,*err,ce]]
            return 41*(1-bi)+30*(1-ji)+48*(1-ti)+30*(1-ai)+.5*sole+.28*hem+.23*abs(ce)+.45*abs(err[2])+.12*abs(err[0]+err[1])+.05*abs(u[0]-orig['yaw'])+.04*abs(u[2])
        def fit(u):
            return minimize(errors,u,method='Powell',bounds=bounds,options={'xtol':.044,'ftol':.0002,'maxiter':6})
        y=orig['yaw'];bounds=[(y-6,y+6),(-10,11),(-1.4,1.4),(-8,8),(-11,11),(-14,14),(.008,.42)]
        sols=[]
        for st in [[y,0,orig['roll'],0,0,0,.20],[sh['yaw'],sh['pitch'],sh['roll'],(sh['ortho']-1.94)*100,0,0,.08]]:
            r=fit(st);sols.append(r)
        r=min(sols,key=lambda z:z.fun);s,_,_=camera(r.x)
        print(NAMES[i],r.fun,errors(r.x,True),s,flush=True)
        for q in new:
            if int(q['name'][-1])!=i:continue
            if q['name'].startswith('bootclose'):continue
            savecam(q,s)
        (HERE/f'build/{tag}_persp.json').write_text(json.dumps(new,indent=1)+'\n')
if __name__=='__main__':solve(*sys.argv[1:])
