"""armfit.py OUT.json view : per-view arm pose delta (Arm xyz, ForeArm twist) fitted to drawing arm skin silhouette (sleeve/jeans occlude)"""
import sys,json,copy,os
import numpy as np
from scipy.optimize import minimize
sys.path.insert(0,os.path.dirname(__file__))
import legfit as L
import glbpose
VIEWS=json.load(open('build/oc74_views.json'));vi=int(sys.argv[2])
D=glbpose.load('build/oc74.glb',meshes=['CharlieBody','suit04_tee','suit04_jeans'])
A=D['meshes']['CharlieBody'][0];T=D['meshes']['suit04_tee'][0];J=D['meshes']['suit04_jeans'][0]
Y0,Y1=330,620
def pose(base,u):
    z=copy.deepcopy(base)
    for k,s in enumerate(('Left','Right')):
        uu=u[4*k:4*k+4]
        e=np.array(z.get(s+'Arm',[0,0,0]),float)+uu[:3];z[s+'Arm']=e.tolist()
        e=np.array(z.get(s+'ForeArm',[0,0,0]),float)+[0,uu[3],0];z[s+'ForeArm']=e.tolist()
    return z
def render(i,p):
    s=VIEWS[i];S=glbpose.bone_mats(D,p);proj,off,w=L.cam(s);off=off+[0,L.Y0-Y0,0];h=Y1-Y0
    zs=[L.raster(L.ap(m['V'],L.mix(m,S))@proj+off,m['F'],h,w) for m in (A,T,J)]
    return (zs[0]>-1e8)&(zs[0]>=np.maximum(zs[1],zs[2])),(zs[1]>-1e8)
def ref(i):a,b=L.crops[i];r=L.seg[Y0:Y1,a:b];return r==1,r==2
def iou(a,b):return float((a&b).sum()/max((a|b).sum(),1))
def score(u):
    sk,te=render(vi,pose(VIEWS[vi]['pose'],u));rs,rt=ref(vi)
    a,b=iou(sk,rs),iou(te,rt);return 2-a-b+.0005*np.sum(np.square(u)),(round(a,4),round(b,4))
print('base',score(np.zeros(8)))
r=minimize(lambda u:score(u)[0],np.zeros(8),method='Powell',options=dict(maxiter=3000,xtol=.1,ftol=1e-5))
print('fit',np.round(r.x,2),score(r.x))
json.dump({vi:dict(u=r.x.tolist(),m=score(r.x)[1],base=score(np.zeros(8))[1])},open(sys.argv[1],'w'))
