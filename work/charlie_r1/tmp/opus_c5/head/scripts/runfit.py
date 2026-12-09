import sys,json;sys.path.insert(0,'scripts');sys.path.insert(0,'.')
from fit import *
from scipy.optimize import minimize
keys=sys.argv[1].split(',');p0=dict(DEF);p0['hfront']=0.0
if len(sys.argv)>3:p0.update(json.load(open(sys.argv[3])))
x0=np.array([p0[k] for k in keys])
def f(x):
    p=dict(p0);p.update(dict(zip(keys,x)));return obj2(p)
B=dict(szf=(.8,1.05),szr=(.7,1.05),zc=(-.06,.06),sxa=(.9,1.05),sx=(.85,1.1),df=(0,.02),dr=(-.005,.03),dm=(-.005,.02),hz=(.4,1),hx=(.7,1),zh=(-.1,-.02))
r=minimize(f,x0,method='Powell',bounds=[B[k] for k in keys],options=dict(maxfev=int(sys.argv[4]) if len(sys.argv)>4 else 300,xtol=1e-3,ftol=1e-5))
p=dict(p0);p.update(dict(zip(keys,map(float,r.x))));print(json.dumps(p));print(score(build(p)),r.fun)
json.dump(p,open(sys.argv[2],'w'),indent=1)
