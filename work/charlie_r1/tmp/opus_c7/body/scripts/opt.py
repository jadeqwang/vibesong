import sys,json;sys.path.insert(0,__import__('os').path.dirname(__file__))
from bf import *
from scipy.optimize import minimize
M=Model();F=Fitter(M);F.upper=lace_mask(F)
g0=np.array([1,1,0,1.,1,0]);v0=F.geom(g0)
base={'lace':{},'iou':{}}
for i in range(4):
    vis,den,up,gap,_=F.view(i,v0,np.zeros(8),F.jeans(g0));base['lace'][i]=up.sum();base['iou'][i]=metrics(vis,M.ref[i])['iou']
def total(g,U,views=(0,1,2,3),info=False):
    v=F.geom(g);jv=F.jeans(g);L=0;inf={}
    for i in views:
        vis,den,up,gap,_=F.view(i,v,U[i],jv);l,d=score_view(F,i,vis,den,up,gap,base)
        L+=l*(1.3 if i<2 else .8);inf[i]=d
        if i>=2:L+=150*max(0,base['iou'][i]-.003-d['iou'])
    reg=.03*sum(np.abs(U[i]).sum() for i in U)+30*np.sum(((np.array(g)-g0)*[1,1,1,1,1,.01])**2)
    return (L+reg,inf) if info else L+reg
mode=sys.argv[1];out=sys.argv[2];free=[int(c) for c in (sys.argv[3] if len(sys.argv)>3 else '0123')]
U={i:np.zeros(8) for i in range(4)}
g=g0.copy()
import os
if os.environ.get('INIT'):
    I=json.load(open(os.environ['INIT']));g=np.array((I['g']+[1,0])[:6] if len(I['g'])<6 else I['g'],float);U={i:np.array(I['U'][str(i)]) for i in range(4)}
print('base',total(g,U,info=True),flush=True)
fixg = mode=='pose'
fixp = mode=='geom'
best=total(g,U)
steps=[(3.,.03),(1.5,.015),(.7,.007),(.3,.003)]
for sp,sg in steps:
    for rnd in range(2):
        if not fixg:
            for k in free:
                for d in (-1,1):
                    gg=g.copy();gg[k]+=d*sg*(1 if k<5 else 300)*(2 if k==2 else 1)
                    val=total(gg,U)
                    if val<best:best=val;g=gg
        if not fixp:
            for i in (0,1):
                for k in range(8):
                    for d in (-2,-1,1,2):
                        uu={**U};uu[i]=U[i].copy();uu[i][k]+=d*sp
                        val=total(g,uu)
                        if val<best:best=val;U=uu
    print(sp,best,g.round(3),{i:U[i].round(1).tolist() for i in (0,1)},flush=True)
b,inf=total(g,U,info=True);print('final',b,inf)
json.dump(dict(g=g.tolist(),U={i:U[i].tolist() for i in U},info=inf),open(out,'w'),indent=1)
