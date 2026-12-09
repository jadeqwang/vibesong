"""oc5x boot fitter: CPU raster of ac4z boots/jeans in the ac4z turnaround cameras."""
import ctypes,json,sys,copy
from pathlib import Path
import numpy as np, cv2
HERE=Path(__file__).resolve().parents[1]
A4=HERE.parents[1]/'astra_c4'; OPUS=HERE.parents[1]/'opus_c3'
sys.path.insert(0,str(OPUS))
from camlib import cam_axes
import glbpose
seg=np.load(OPUS/'seg_body_turn.npz')['cls']
crops=[c['crop'] for c in json.loads((OPUS/'xcc_cam2.json').read_text())]
Y0,Y1=800,970
def mix(p,r): return np.einsum('nk,nkij->nij',p['W'],r[p['J']])
def apply(v,m): return np.einsum('nij,nj->ni',m[:,:3,:3],v)+m[:,:3,3]
_fn=ctypes.CDLL(str(OPUS/'ac_raster.so')).raster
def raster(uv,f,h,w,tri=False):
    uv=np.ascontiguousarray(uv,'f');f=np.ascontiguousarray(f,'i')
    t=np.full((h,w),-1,'i');bc=np.zeros((h,w,3),'f');z=np.full((h,w),-1e9,'f')
    _fn(w,h,len(f),*[x.ctypes.data_as(ctypes.c_void_p) for x in (uv,f,t,bc,z)])
    return (z,t) if tri else z
def smooth(lo,hi,v):
    t=np.clip((v-lo)/(hi-lo),0.,1.);return t*t*(3-2*t)
class Model:
    def __init__(self,glb=A4/'build/ac4z.glb',shots=A4/'build/ac4z_body4.json'):
        self.d=glbpose.load(str(glb),meshes=['boots_work','suit04_jeans'])
        self.boot=self.d['meshes']['boots_work'][0]; self.jean=self.d['meshes']['suit04_jeans'][0]
        self.shots=json.loads(Path(shots).read_text())
        self.ref=[seg[Y0:Y1,a:b]==4 for a,b in crops]
        self.refd=[seg[Y0:Y1,a:b]==3 for a,b in crops]
    def cam(self,s):
        ex,ey=cam_axes(s['yaw'],s['pitch'],s['roll']);w,h=s['res'];a=h/s['ortho']
        proj=np.stack([ex*a,-ey*a,np.cross(ex,ey)],1)
        off=np.array([(w-1)/2,(h-1)/2-Y0,0])-np.asarray(s['target'])@proj
        return proj,off,w
    def render(self,i,pose=None,bootV=None,jeanV=None,tri=False):
        s=self.shots[i];pose=pose or s['pose']
        rig=glbpose.bone_mats(self.d,pose);proj,off,w=self.cam(s);h=Y1-Y0
        bv=self.boot['V'] if bootV is None else bootV; jv=self.jean['V'] if jeanV is None else jeanV
        bw=apply(bv,mix(self.boot,rig)); jw=apply(jv,mix(self.jean,rig))
        zb,tb=raster(bw@proj+off,self.boot['F'],h,w,True)
        zj=raster(jw@proj+off,self.jean['F'],h,w)
        vis=(zb>-1e8)&(zb>=zj)
        if tri: return vis,tb,zj>-1e8,bw
        return vis
def metrics(m,r):
    row=np.arange(m.shape[0])[:,None]
    edge=lambda s:np.where(s,row,-1).max(0)
    em,er=edge(m),edge(r);use=(em>=0)&(er>=0)
    return dict(area=int(m.sum()),iou=round(float((m&r).sum()/max((m|r).sum(),1)),3),sole_mae=round(float(np.mean(abs(em[use]-er[use]))),2))

class Fitter:
    """Geometry params g (shared) + per-view pose deltas u."""
    def __init__(self,M):
        self.M=M;b=M.boot;V=b['V']
        d=M.jean;faces=d['F'][d['V'][d['F'],1].min(1)<.32];ix,inv=np.unique(faces,return_inverse=True)
        self.jix=ix;self.jl={k:d[k][ix] for k in ['V','W','J']};self.jl['F']=inv.reshape(faces.shape)
        self.side=np.sign(V[:,0])
        # per-foot frame in bind space: forward axis from heel to toe on sole ring
        self.frames={}
        for s in (-1,1):
            k=(self.side==s)&(V[:,1]<0.0)
            P=V[k][:,[0,2]];c=P.mean(0);U,S,Wt=np.linalg.svd(P-c);fw=Wt[0]
            if fw[1]<0:fw=-fw
            self.frames[s]=(np.array([c[0],0,c[1]]),np.array([fw[0],0,fw[1]]),np.array([fw[1],0,-fw[0]]))
        self.ysole=V[:,1].min()
        fc=V[b['F']].mean(1);self.upper=fc[:,1]>0.07   # laces/tongue/collar band
        self.fc=fc
        self.base_vis={}
    def geom(self,g):
        g=list(g)+[1,0][len(g)-4:] if len(g)<6 else g
        sw,sl,td,sh,sh2,dj=g[:6]  # width, length, toe-box drop, lower-boot height, whole-upper height, jeans hem drop(mm)
        V=self.M.boot['V'].copy();out=V.copy()
        for s in (-1,1):
            k=self.side==s;o,fw,lat=self.frames[s];P=V[k]-o
            t=P@fw;l=P@lat;y=P[:,1]
            h=1-smooth(.10,.15,y)          # full effect on lower boot, none at collar
            tn=t+(sl-1)*t*h; ln=l+(sw-1)*l*h
            # toe box: forward of the ball, squash height above the sole slab
            toe=smooth(.02,.12,t)*h
            base=0.004
            yn=np.where(y>base,base+(y-base)*(1-td*toe)*(1+(sh-1)*h)*sh2,y)
            out[k]=o+np.outer(tn,fw)+np.outer(ln,lat)+np.outer(yn-0,[0,1,0])*1
            out[k,1]=yn
        return out
    def jeans(self,g,full=False):
        dj=g[5] if len(g)>5 else 0
        V=(self.M.jean['V'] if full else self.jl['V']).copy()
        V[:,1]-=.001*dj*(1-smooth(.11,.22,V[:,1]))
        return V
    def pose(self,i,u):
        z=copy.deepcopy(self.M.shots[i]['pose'])
        for k,sd in enumerate(('Right','Left')):
            for bone,off,n in [('Foot',0,3),('Leg',3,1)]:
                e=np.asarray(z.get(sd+bone,[0,0,0]),float);e[:n]+=u[4*k+off:4*k+off+n];z[sd+bone]=e.tolist()
        return z
    def view(self,i,bv,u,jv=None):
        M=self.M;s=M.shots[i];pose=self.pose(i,u)
        rig=glbpose.bone_mats(M.d,pose);proj,off,w=M.cam(s);h=Y1-Y0
        bw=apply(bv,mix(M.boot,rig));jw=apply(self.jl['V'] if jv is None else jv,mix(self.jl,rig))
        zb,tb=raster(bw@proj+off,M.boot['F'],h,w,True);zj=raster(jw@proj+off,self.jl['F'],h,w)
        vis=(zb>-1e8)&(zb>=zj);den=(zj>-1e8)&~vis
        up=vis&self.upper[np.maximum(tb,0)]
        L=M.boot['V'][:,0]<0
        gap=bw[~L,0].min()-bw[L,0].max()
        return vis,den,up,gap,bw

def lace_mask(F):
    """Triangles of the lace/tongue strip: near the foot midline, above the vamp, forward of the collar back."""
    V=F.M.boot['V'];fc=F.fc;lace=np.zeros(len(fc),bool)
    sf=np.sign(fc[:,0])
    for s in (-1,1):
        o,fw,lat=F.frames[s];P=fc-o;t=P@fw;l=P@lat
        lace|=(sf==s)&(abs(l-0.0)<0.035)&(fc[:,1]>0.05)&(t>-0.01)
    return lace
def score_view(F,i,vis,den,up,gap,base):
    r=F.M.ref[i];rd=F.M.refd[i]
    m=metrics(vis,r)
    lo=slice(40,None)
    dn=den[lo];rdn=rd[lo]
    diou=(dn&rdn).sum()/max((dn|rdn).sum(),1)
    L=40*(1-m['iou'])+12*(1-diou)+m['sole_mae']+.25*abs(m['area']-r.sum())/100
    L+=.02*max(0,.9*base['lace'][i]-up.sum())
    L+=max(0,.004-gap)*700
    return L,dict(m,diou=round(float(diou),3),lace=int(up.sum()))
