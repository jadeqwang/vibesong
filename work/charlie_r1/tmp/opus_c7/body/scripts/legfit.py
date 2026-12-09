"""legfit.py: CPU silhouette refit of per-view leg pose (jeans+boots) with forward-only knees.
usage: legfit.py OUT.json [--views 0,1,3] [--wk 1.0]"""
import sys,json,copy,ctypes,argparse
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Rot
from scipy.optimize import minimize
H=Path(__file__).resolve().parents[1];O=H.parents[1]/'opus_c3'
sys.path.insert(0,str(O));import glbpose
from camlib import cam_axes
seg=np.load(H/'seg_body_turn.npz')['cls'];crops=[c['crop'] for c in json.load(open(H/'xcc_cam2.json'))]
_fn=ctypes.CDLL(str(O/'ac_raster.so')).raster
def raster(uv,f,h,w):
    uv=np.ascontiguousarray(uv,'f');f=np.ascontiguousarray(f,'i')
    t=np.full((h,w),-1,'i');bc=np.zeros((h,w,3),'f');z=np.full((h,w),-1e9,'f')
    _fn(w,h,len(f),*[x.ctypes.data_as(ctypes.c_void_p) for x in (uv,f,t,bc,z)]);return z
Y0,Y1=600,975
import os
D=glbpose.load(os.environ.get('LEGGLB',str(H/'build/oc5u.glb')),meshes=['boots_work','suit04_jeans'])
B=D['meshes']['boots_work'][0];Jn=D['meshes']['suit04_jeans'][0]
views=json.load(open(H/'build/oc5u_views.json'))
def E2R(e):a,b,c=e;return Rot.from_euler('YXZ',[b,a,c],degrees=True).as_matrix()
def R2E(R):b,a,c=Rot.from_matrix(R).as_euler('YXZ',degrees=True);return [float(a),float(b),float(c)]
def cam(s):
    ex,ey=cam_axes(s['yaw'],s['pitch'],s['roll']);w,h=s['res'];a=h/s['ortho']
    proj=np.stack([ex*a,-ey*a,np.cross(ex,ey)],1);off=np.array([(w-1)/2,(h-1)/2-Y0,0])-np.asarray(s['target'])@proj
    return proj,off,w
def mix(p,S):return np.einsum('nk,nkij->nij',p['W'],S[p['J']])
def ap(v,m):return np.einsum('nij,nj->ni',m[:,:3,:3],v)+m[:,:3,3]
def newpose(base,u):
    """u per side (R,L): [up_x, up_z, leg_x, up_y]; foot keeps global rotation."""
    z=copy.deepcopy(base)
    for k,s in enumerate(('Right','Left')):
        uu=u[4*k:4*k+4]
        Ru=E2R(base.get(s+'UpLeg',[0,0,0]));Rl=E2R(base.get(s+'Leg',[0,0,0]));Rf=E2R(base.get(s+'Foot',[0,0,0]))
        eu=np.array(base.get(s+'UpLeg',[0,0,0]),float)+[uu[0],uu[3],uu[1]];el=np.array(base.get(s+'Leg',[0,0,0]),float)+[uu[2],0,0]
        Ru2,Rl2=E2R(eu),E2R(el)
        z[s+'UpLeg']=eu.tolist();z[s+'Leg']=el.tolist();z[s+'Foot']=R2E(np.linalg.inv(Ru2@Rl2)@Ru@Rl@Rf)
    return z
def knees(pose):
    p=glbpose.joint_pos(D,pose);o={}
    for s in ('Left','Right'):
        h,k,f,t=p[s+'UpLeg'],p[s+'Leg'],p[s+'Foot'],p[s+'ToeBase'];fw=t-f;fw[1]=0;fw/=np.linalg.norm(fw)
        m=h+(f-h)*((k-h)@(f-h))/((f-h)@(f-h));u=k-h;w=f-k
        o[s]=dict(fwd=float((k-m)@fw),bend=float(np.degrees(np.arccos(u@w/np.linalg.norm(u)/np.linalg.norm(w)))),foot=f.round(4).tolist())
    return o
def render(i,pose):
    s=views[i];S=glbpose.bone_mats(D,pose);proj,off,w=cam(s);h=Y1-Y0
    bw=ap(B['V'],mix(B,S));jw=ap(Jn['V'],mix(Jn,S))
    zb=raster(bw@proj+off,B['F'],h,w);zj=raster(jw@proj+off,Jn['F'],h,w)
    boot=(zb>-1e8)&(zb>=zj);jean=(zj>-1e8)&~boot
    return jean,boot
def ref(i):
    a,b=crops[i];r=seg[Y0:Y1,a:b];return r==3,r==4
def iou(a,b):return float((a&b).sum()/max((a|b).sum(),1))
def score(i,pose,wk):
    j,b=render(i,pose);rj,rb=ref(i)
    sil=iou(j|b,rj|rb);bi=iou(b,rb);ji=iou(j,rj)
    kn=knees(pose);pen=sum(max(0,-kn[s]['fwd']*100)**2 for s in kn)   # hyperextension cm^2
    WB=float(os.environ.get('WB','20'));return 40*(1-sil)+WB*(1-bi)+10*(1-ji)+wk*pen,dict(sil=round(sil,4),boot=round(bi,4),jean=round(ji,4),knee={s:(round(kn[s]['fwd']*100,1),round(kn[s]['bend'],1)) for s in kn})
if __name__=='__main__':
    ap_=argparse.ArgumentParser();ap_.add_argument('out');ap_.add_argument('--views',default='0,1,3');ap_.add_argument('--wk',type=float,default=1.0)
    a=ap_.parse_args();res={}
    for i in map(int,a.views.split(',')):
        base=views[i]['pose'];L0,m0=score(i,base,a.wk);print(i,'base',round(L0,3),m0,flush=True)
        best=None
        kn=knees(base)
        inits=[np.zeros(8)]
        # flipped-knee init: for hyperextended legs swap thigh/shin pitch sign
        f=np.zeros(8)
        for k,s in enumerate(('Right','Left')):
            if kn[s]['fwd']<0:
                ux=base.get(s+'UpLeg',[0,0,0])[0];lx=base.get(s+'Leg',[0,0,0])[0];f[4*k]=-2*ux;f[4*k+2]=-2*lx
        if f.any():inits.append(f)
        for u0 in inits:
            r=minimize(lambda u:score(i,newpose(base,u),a.wk)[0],u0,method='Powell',options=dict(maxiter=3000,xtol=.05,ftol=1e-4))
            L,m=score(i,newpose(base,r.x),a.wk);print(i,'init',np.round(u0,1),'->',round(L,3),m,np.round(r.x,2),flush=True)
            if best is None or L<best[0]:best=(L,r.x.tolist(),m)
        res[i]=dict(u=best[1],m=best[2],base=m0)
    Path(a.out).write_text(json.dumps(res,indent=1))
