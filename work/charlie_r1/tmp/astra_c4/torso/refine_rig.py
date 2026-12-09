"""Refine shared hem-ring heights using four visible, depth-tested edge projections."""
from fit import *
from scipy.interpolate import CubicSpline
import time
dr0=glbpose.load(str(OP/'build/oc02.glb'),meshes=['suit04_tee','suit04_jeans'])
DATA=[]
for i,sh in enumerate(SHOTS):
    S=glbpose.bone_mats(dr0,sh['pose']);w,h=sh['res'];mm=masks(i,OP/'r_oc02id');dr=masks(i)
    js=dr0['meshes']['suit04_jeans'][0];q=projected(js['V'],js,sh,S);q[:,1]-=475;_,_,jz=raster(q,js['F'],50,w)
    ms=dr0['meshes']['suit04_tee'][0];vv=ms['V'];ff=ms['F'];fs=ff[(vv[ff,1].min(1)<.90)];u,inv=np.unique(fs,return_inverse=True);f=inv.reshape(fs.shape)
    mesh={k:ms[k][u] for k in ['W','J','V']};v=mesh['V'];q=projected(v,mesh,sh,S);q[:,1]-=475
    # Front lower shirt rests on the upper legs. Blend both hips across
    # the front center, with no cross-leg influence at either side seam.
    leg=np.clip(.5+v[:,0]/.14,0,1)
    front=ease(.01,.095,v[:,2])*lower_hem(v)
    Jleg=[]
    for shift in [0,1]:
        legmesh=dict(mesh);legmesh['J']=np.tile([dr0['jnames'].index('LeftUpLeg'),dr0['jnames'].index('RightUpLeg'),0,0],(len(v),1))
        legmesh['W']=np.c_[leg,1-leg,np.zeros((len(v),2))]
        Jleg.append((projected(v+np.array([0,shift,0]),legmesh,sh,S)-projected(v+np.array([0,shift,0]),mesh,sh,S))*front[:,None])
    J=projected(v+np.array([0,1,0]),mesh,sh,S)-projected(v,mesh,sh,S)
    mat=np.stack([angval(v,z)*lower_hem(v) for z in np.eye(NANG)],axis=1)
    def bot(c,visible=False):
        arr=np.where(c,np.arange(len(c))[:,None]+475,-10).max(0)
        if visible:
            arr[:]=-100
            for col in range(w):
                ys=np.flatnonzero(c[:,col])+475
                cuts=[p for p in np.split(ys,np.where(np.diff(ys)>1)[0]+1) if len(p)>=10 and p[0]<483]
                if cuts:arr[col]=cuts[0][-1]
        return arr
    mod=bot(mm[475:525]==2,True);draw=bot(dr[475:525]==2,True)
    def calc(q,f,jz):
        _,_,tz=raster(q,f,len(jz),jz.shape[1]);return bot(tz>np.maximum(-1e8,jz))
    base=calc(q,f,jz)
    ok=(abs(base-mod)<=3)&(mod>484)&(draw>486)&(draw<=511)
    a=np.flatnonzero(mm[460]==2);a0,a1=a[[0,-1]];x=np.arange(w);center=abs(x-(a0+a1)/2)<.18*(a1-a0)
    DATA.append((q,J,mat,f,jz,base,mod,draw,ok,center,Jleg))
def objective(z,verbose=False):
    allv=0;meas=[]
    for i,(q,J,mat,f,jz,base,mod,draw,ok,center,Jleg) in enumerate(DATA):
        dz=(mat@z[:-1])[:,None]; res=calc(q+z[-1]*Jleg[0]+(J+z[-1]*(Jleg[1]-Jleg[0]))*dz,f,jz)-base+mod
        e=(res-draw)[ok];w=np.array([1.8,1.45,.55,.85])[i];r=np.sqrt(1+e**2)-1
        mid=ok&center
        cen=np.median(res[mid]) if mid.any() else None
        if cen is not None:
            dc=abs(cen-[502,502,496,501][i]);allv+=w*[1.7,1.0,.25,.6][i]*dc
        allv+=w*(r.mean()*[1.2,1.3,.8,1.][i]+max(0,abs(e).mean()-[2.4,4.0,3.2,1.1][i])*1.5);meas.append((round(float(abs(e).mean()),2),cen))
    a=np.diff(np.r_[z[:-1],z[:2]],2)*1000
    allv+=.025*np.abs(a).mean()+.001*(a**2).mean()+.004*np.abs(z[:-1]*1000).mean()+z[-1]*.55
    return (allv,meas) if verbose else allv
params=json.loads((ROOT/'params.json').read_text());z=np.array(params['hem'])
seeds=[]
for gain in [.10,.20,.28,.36]:
    cand=np.r_[z,gain]
    for step in [5,3,1.5,.8]:
        for passn in range(2):
            for c in range(NANG):
                diff=np.minimum((np.arange(NANG)-c)%NANG,(c-np.arange(NANG))%NANG)
                wt=np.exp(-.5*(diff/1.5)**2)
                best=cand;bv=objective(cand)
                for k in [-2,-1,1,2]:
                    zz=np.r_[np.clip(cand[:-1]+(step*.001*k)*wt,-.014,.027),gain]
                    val=objective(zz)
                    if val<bv-.002:best=zz;bv=val
                cand=best
    print(gain,objective(cand,True),flush=True)
    seeds.append(cand)
    (ROOT/'tmp'/f'rig{gain:.2f}.json').write_text(json.dumps(dict(hem=cand[:-1].round(6).tolist(),leg_blend=gain)))
best=min(seeds,key=objective)
params['hem']=np.round(best[:-1],6).tolist()
params['leg_blend']=float(best[-1])
(ROOT/'params_rig.json').write_text(json.dumps(params,indent=2)+'\n')
