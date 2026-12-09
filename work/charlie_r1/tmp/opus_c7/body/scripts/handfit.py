"""handfit.py OUT.json : shared finger-curl delta (per hand) fitted to drawing hand silhouettes in views 0,1,3"""
import sys,json,copy,os
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
sys.path.insert(0,os.path.dirname(__file__))
import legfit as L
import glbpose
VIEWS=json.load(open(os.environ.get('HVIEWS','build/oc74_views.json')))
D=glbpose.load('build/oc74.glb',meshes=['CharlieBody']);A=D['meshes']['CharlieBody'][0]
Y0,Y1=500,620
FING=[f+n for f in ('Index','Middle','Ring','Pinky') for n in '12']
def pose(base,u):
    z=copy.deepcopy(base)
    for k,s in enumerate(('Left','Right')):
        uu=np.array(u[4*k:4*k+4]);sg=1 if s=='Left' else -1
        for f in FING:
            e=np.array(z.get(s+'Hand'+f,[0,0,0]),float);e+=[uu[0],sg*uu[1],sg*uu[2]];z[s+'Hand'+f]=e.tolist()
        for f in ('Thumb1','Thumb2'):
            e=np.array(z.get(s+'Hand'+f,[0,0,0]),float);e+=[0,0,sg*uu[3]];z[s+'Hand'+f]=e.tolist()
    return z
def render(i,p):
    s=VIEWS[i];S=glbpose.bone_mats(D,p);proj,off,w=L.cam(s);off=off+[0,L.Y0-Y0,0]
    v=L.ap(A['V'],L.mix(A,S));z=L.raster(v@proj+off,A['F'],Y1-Y0,w);return z>-1e8
def ref(i):a,b=L.crops[i];return L.seg[Y0:Y1,a:b]==1
def score(u,vs=(0,1,3)):
    tot=0;m={}
    for i in vs:
        r=render(i,pose(VIEWS[i]['pose'],u));d=ref(i)
        io=float((r&d).sum()/max((r|d).sum(),1));tot+=1-io;m[i]=(round(io,4),int(r.sum()),int(d.sum()))
    return tot+.0005*np.sum(np.square(u)),m
if __name__=='__main__':
    print('base',score(np.zeros(8)))
    best=None
    for u0 in (np.zeros(8),np.array([20,0,0,0,20,0,0,0.]),np.array([0,0,20,0,0,0,20,0.]),np.array([-20,0,0,0,-20,0,0,0.])):
        r=minimize(lambda u:score(u)[0],u0,method='Powell',options=dict(maxiter=2000,xtol=.1,ftol=1e-4))
        sc=score(r.x);print(np.round(u0),'->',np.round(r.x,1),sc,flush=True)
        if best is None or sc[0]<best[0]:best=(sc[0],r.x.tolist(),sc[1])
    json.dump(dict(u=best[1],m=best[2]),open(sys.argv[1],'w'))
