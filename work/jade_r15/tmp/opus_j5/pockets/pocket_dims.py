"""Projected pocket boxes (panel px) from the garment npz + pocket params: visible (camera-facing) vertices inside each pocket panel.
usage: pocket_dims.py name=STEM_pants.npz:PARAMS.json|- ...   (- = aj12 defaults)"""
import sys,os,json,numpy as np
A='/home/jade/Documents/vibesong/work/jade_r15/tmp/astra_body';WB=os.getcwd()
sys.path.insert(0,A);sys.path.insert(0,A+'/tools')
args=[(a.split('=')[0],*a.split('=')[1].split(':')) for a in sys.argv[1:]]
os.chdir(A);import cam,comparison as C,garm
os.chdir(WB)
DEF=[(.466,.742,.100,.057,.060,.568),(.151,.350,.092,.060,.060,None)]
def panel(x,z,x0,x1,z0,z1,corner=.004):
    dx=abs(x-(x0+x1)/2)-(x1-x0)/2+corner;dz=abs(z-(z0+z1)/2)-(z1-z0)/2+corner
    return corner-np.hypot(np.maximum(dx,0),np.maximum(dz,0))-np.minimum(np.maximum(dx,dz),0)
gl=lambda X: np.stack([X[:,0],X[:,2],-X[:,1]],1)
for name,npz,pj in args:
    PK={} if pj=='-' else json.load(open(pj)); pk=PK.get('pockets',DEF)
    G=np.load(npz);V=G['V'];N=garm.vnormals(V,G['F'].astype(int))
    th=np.tile(np.linspace(0,2*np.pi,161),600);th=(th+np.pi)%(2*np.pi)-np.pi;X=th*.117;z=V[:,2]
    leg=np.repeat([0,1],48300)
    out={}
    for v in ('front','profile','back','q34'):
        r,u,b=cam.basis(cam.YAW[v]);facing=gl(N)@b>0.15
        p=cam.project(gl(V),v)[0];p[:,0]-=C.centers[C.views.index(v)]-224
        for pn,(z0,z1,ww,flap,xo,zl) in zip(('thigh','calf'),pk):
            xp=X+xo-.008*(z-z0);inside=(panel(xp,z,-ww,ww,z0,z1)>0)&facing
            best=None
            for L in (0,1):
                m=inside&(leg==L)
                if m.sum()<20: continue
                w=np.ptp(p[m,0]);h=np.ptp(p[m,1])
                if best is None or w>best[0]: best=(round(float(w),1),round(float(h),1),round(float(h/w),2),[int(p[m,0].min()),int(p[m,0].max()),int(p[m,1].min()),int(p[m,1].max())])
            out[f'{v}_{pn}']=best
    print(name,json.dumps(out))
