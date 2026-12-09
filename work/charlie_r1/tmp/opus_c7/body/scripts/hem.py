"""Tee hem front-centre lowering on ac4z. CPU raster of tee+jeans in ac4z cameras."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bf import *
HY0,HY1=430,560
class Hem:
    def __init__(s,glb=A4/'build/ac4z.glb'):
        s.d=glbpose.load(str(glb),meshes=['suit04_tee','suit04_jeans','Body'])
        s.tee=s.d['meshes']['suit04_tee'][0];s.jean=s.d['meshes']['suit04_jeans'][0]
        s.shots=json.loads((A4/'build/ac4z_body4.json').read_text())
        V=s.tee['V'];s.az=np.arctan2(V[:,0],V[:,2]+.006)
        # rim height per azimuth bin (lowest tee vertex), smooth
        bins=np.linspace(-np.pi,np.pi,73);idx=np.digitize(s.az,bins)
        low=np.array([V[idx==k,1].min() if np.any(idx==k) else np.nan for k in range(1,73)])
        s.rim=np.interp(s.az,(bins[:-1]+bins[1:])/2,low,period=2*np.pi)
        s.dh=V[:,1]-s.rim
        s.ref=[seg[:,a:b] for a,b in crops]
    def deform(s,p):
        A,sig,B,phi,sigb=p   # front drop (mm), front width (deg), side lift (mm) at +-phi deg
        a=np.degrees(s.az)
        prof=A*np.exp(-.5*(a/sig)**2)-B*(np.exp(-.5*((a-phi)/sigb)**2)+np.exp(-.5*((a+phi)/sigb)**2))
        w=1-smooth(.06,.16,s.dh)
        V=s.tee['V'].copy();V[:,1]-=.001*prof*w
        return V
    def render(s,i,V):
        sh=s.shots[i];rig=glbpose.bone_mats(s.d,sh['pose'])
        ex,ey=cam_axes(sh['yaw'],sh['pitch'],sh['roll']);w,h=sh['res'];a=h/sh['ortho']
        proj=np.stack([ex*a,-ey*a,np.cross(ex,ey)],1);off=np.array([(w-1)/2,(h-1)/2,0])-np.asarray(sh['target'])@proj
        zt=raster(apply(V,mix(s.tee,rig))@proj+off,s.tee['F'],h,w);zj=raster(apply(s.jean['V'],mix(s.jean,rig))@proj+off,s.jean['F'],h,w)
        C=np.zeros((h,w),np.uint8);C[zj>-1e8]=3;C[(zt>-1e8)&(zt>=zj)]=2
        return C
def bottom(C,x):
    a=np.flatnonzero(C[460:521,x]==2)+460
    for r in np.split(a,np.where(np.diff(a)>1)[0]+1):
        if len(r)>12 and r[0]<=475:return r[-1]
    return -1
def hem_meas(C,ref):
    row=np.where(C[460]==2)[0];center=(row[0]+row[-1])/2;w=np.ptp(row)
    cols=range(int(center-.2*w),int(center+.2*w)+1)
    hm=float(np.median([np.flatnonzero(C[:,x]==2).max() for x in cols if np.any(C[:,x]==2)]))
    aa=np.array([bottom(ref,x) for x in range(C.shape[1])]);bb=np.array([bottom(C,x) for x in range(C.shape[1])])
    v=(aa>485)&(aa<513)&(bb>480)
    return hm,round(float(abs(aa[v]-bb[v]).mean()),2)
