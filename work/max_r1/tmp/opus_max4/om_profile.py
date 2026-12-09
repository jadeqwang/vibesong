import sys,json,numpy as np
from am_standing import registered
for v,d,im,m,reg in registered(sys.argv[1]):
    if v!='side':continue
    print('reg',reg)
    def row(mask,y):
        xs=np.flatnonzero(mask[y]);return (int(xs[0]),int(xs[-1])) if len(xs) else None
    out={}
    for y in (60,80,100,120,140,160,180,200,215,230,260,282,300,350,450,600,800,940):
        out[y]=(row(d,y),row(m,y))
    for y,(a,b) in out.items():
        print(y,'drawing',a,'model',b, 'centre d/m',None if not a else (a[0]+a[1])/2,None if not b else (b[0]+b[1])/2)
    yd=np.where(d.any(1))[0];ym=np.where(m.any(1))[0];print('top/bottom drawing',yd[0],yd[-1],'model',ym[0],ym[-1])
