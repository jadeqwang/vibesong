"""fit2.py KEYS OUT.json START.json [maxfev]: Powell refit with the skull clamp inside the model (hair can't sink into skull/neck)."""
import sys,json;sys.path.insert(0,'scripts');sys.path.insert(0,'.')
import fit
from fit import *
from scipy.optimize import minimize
bp=[m for m in b.J['meshes'] if m['name']=='Body'][0]['primitives'][0]['attributes']
SKL=Skull(b.get(bp['POSITION']).astype(float),b.get(bp['NORMAL']).astype(float),0.004)
PRS={}
def build2(p):
    P={};pr=None
    if p.get('prot'):
        key=tuple(p['prot'])
        if key not in PRS:PRS[key]=Protect(P0[('Body',0)][0],*key)
        pr=PRS[key]
    for k,(V,F) in P0.items():
        if k[0]=='cap':
            fn=lambda X:apply_cap(X,p)
            if p.get('capfreeze'):fn=capfreeze(fn,*p['capfreeze'])
        elif k[0] in('fringe','CharlieRightCurlEnds'):fn=lambda X:apply_hair_c(X,p,cv0,SKL)
        else:P[k]=(V,F);continue
        if pr is not None:fn=protected(fn,pr)
        if p.get('hairfreeze'):fn=capfreeze(fn,*p['hairfreeze'])
        if p.get('yfreeze'):fn=yfreeze(fn,*p['yfreeze']) if len(p['yfreeze'])==2 else yxfreeze(fn,*p['yfreeze'])
        P[k]=(fn(V),F)
        continue
        if 0:pass
        else:P[k]=(V,F)
    return P
def obj3(p):
    P=build2(p);s=score(P);pen=max(0,clearance(P)+0.003)*200
    return -(s[0][0]+s[1][0]+2*s[2][0]+1.5*s[3][0]+0.5*s[3][1])+pen,s
if __name__=='__main__':
    keys=sys.argv[1].split(',');p0=dict(DEF);p0.update(json.load(open(sys.argv[3])))
    B=dict(szf=(.8,1.05),szr=(.7,1.05),zc=(-.06,.06),sxa=(.9,1.05),sx=(.85,1.1),df=(0,.02),dr=(-.005,.03),dm=(-.005,.02),hz=(.3,1),hx=(.7,1),zh=(-.1,-.02),hy0=(1.28,1.45),hy1=(1.34,1.50))
    print('start',obj3(p0))
    def f(x):
        p=dict(p0);p.update(dict(zip(keys,x)))
        if p['hy1']<p['hy0']+0.02:return 0.
        return obj3(p)[0]
    r=minimize(f,np.array([p0[k] for k in keys]),method='Powell',bounds=[B[k] for k in keys],options=dict(maxfev=int(sys.argv[4]) if len(sys.argv)>4 else 200,xtol=1e-3,ftol=1e-5))
    p=dict(p0);p.update(dict(zip(keys,map(float,r.x))));p['clamp']=0.004
    print(json.dumps(p));print(obj3(p))
    json.dump(p,open(sys.argv[2],'w'),indent=1)
