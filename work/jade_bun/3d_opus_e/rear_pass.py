"""Round the lower return of the Hunyuan whorl and draw broad, loose folds over the back."""
import sys
import numpy as np
from types import SimpleNamespace
from messy import Fold
from hair_geometry import join,unit,subset
import rounded
def smooth(x):
    t=np.clip(x,0,1)
    return t*t*(3-2*t)
def roll(v):
    x,y,z=v.T
    surface=smooth((-.045-z)/.058)
    upper=smooth((y-1.571)/.055)
    mid=np.exp(-((y-1.602)/.036)**2)
    low=smooth((1.558-y)/.034)
    w=surface*upper
    return np.c_[x*(1-.065*low),y-.027*w+.007*low*surface,
                 z-.035*surface*mid+.017*surface*low]
def build():
    h=rounded.build()
    sel=h['region']==4;v=h['V'][sel]; eps=1e-6
    jac=np.stack([(roll(v+eps*e)-roll(v-eps*e))/(2*eps) for e in np.eye(3)],axis=-1)
    h['V'][sel]=roll(v)
    h['flow'][sel]=unit(np.einsum('nij,nj->ni',jac,h['flow'][sel]))
    h['N'][sel]=unit(np.linalg.solve(jac.transpose(0,2,1),h['N'][sel,:,None])[:,:,0])
    a=SimpleNamespace(width=.064,height=.052,depth=.039,y=1.580,z=-.116,crown=False,round=True)
    fold=Fold(a)
    # The back of the knot has curved grouping across the hair-stick lines.
    # Only the posterior half of the folded surface is needed; its edge tucks under the Hunyuan strands.
    surf=fold.core();v=surf['V'];f=surf['F'];surf=subset(surf,f[(v[f,2]<-.110).all(1)])
    for spec in [(.17,1.74,-.26,.38,.006,.013,.005,.7),(.13,1.62,1.21,-.18,.009,.014,.006,1.2),
                 (.23,1.72,2.51,.39,.006,.012,.005,2.4),(.32,1.77,3.52,-.31,.008,.014,.006,.4),
                 (.14,1.72,4.88,.19,.006,.012,.005,3.0)]:
        surf=join(surf,fold.lock(*spec))
    return join(h,surf)
if __name__=='__main__':np.savez(sys.argv[1],**build())
