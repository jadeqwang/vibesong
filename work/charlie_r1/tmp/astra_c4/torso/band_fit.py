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
    leg=np.clip(.5+v[:,0]/.32,0,1)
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
    loss=0;meas=[]
    for i,(q,J,mat,f,jz,base,mod,draw,ok,center,Jleg) in enumerate(DATA):
        dz=(mat@z[:-1])[:,None]
        res=calc(q+z[-1]*Jleg[0]+(J+z[-1]*(Jleg[1]-Jleg[0]))*dz,f,jz)-base+mod
        err=(res-draw)[ok]; x=np.flatnonzero(ok)
        if i==1: err=err-2.0
        # Compare the sewn line's curve as well as its global placement.
        # Low-frequency residual catches the large left-to-right wave the center median missed.
        med=np.median(err); spread=np.sqrt(np.mean((err-med)**2))
        edges=np.mean(np.abs(err));w=[1.5,3.1,.35,.8][i]
        loss+=w*(edges+1.4*spread+.1*abs(med))
        if i==0:loss+=max(edges-3.5,0)*2.1
        if i==1:loss+=max(spread-1.35,0)*2.0
        if i==3:loss+=max(edges-1.3,0)*1.0
        meas.append((round(edges,2),round(spread,2),round(med,2)))
    a=np.diff(np.r_[z[:-1],z[:2]],2)*1000
    loss+=.04*np.abs(a).mean()+.009*(a**2).mean()
    return (loss,meas) if verbose else loss
params=json.loads((ROOT/'params.json').read_text())
# Start with a complete lift of the low front arc for the eye-level 3/4 camera.
base_z=np.array(params['hem'])
base_z+=.012*np.maximum(0,np.cos(np.arange(NANG)*2*np.pi/NANG))**2
seeds=[]
for gain in [0,.2,.35,.5]:
    cand=np.r_[base_z,gain]
    for step in [6,4,2,1.,.6]:
        for passn in range(2):
            for c in range(NANG):
                diff=np.minimum((np.arange(NANG)-c)%NANG,(c-np.arange(NANG))%NANG)
                wt=np.exp(-.5*(diff/1.2)**2)
                best=cand;bv=objective(cand)
                for k in [-2,-1,1,2]:
                    zz=np.r_[np.clip(cand[:-1]+(step*.001*k)*wt,-.014,.029),gain]
                    val=objective(zz)
                    if val<bv-.002:best=zz;bv=val
                cand=best
    print(gain,objective(cand,True),flush=True)
    seeds.append(cand)
best=min(seeds,key=objective)
params['hem']=np.round(best[:-1],6).tolist()
params['leg_blend']=float(best[-1])
params['leg_width']=.32
(ROOT/'params_band.json').write_text(json.dumps(params,indent=2)+'\n')
