"""Skin opening profile below the chin: width of the central skin run per row (registered px)."""
import sys,json,numpy as np
from am_standing import registered,art
def skin(im):
    a=im.astype(int);b,g,r=a[...,0],a[...,1],a[...,2];return (r-b>38)&(r>140)&(r>g)&(g>b)
def profile(im,cx,rows=range(200,305,5)):
    s=skin(im);out={}
    for y in rows:
        xs=np.flatnonzero(s[y,cx-60:cx+60])
        if len(xs)==0:out[y]=0;continue
        # central run containing/closest to cx
        runs=np.split(xs,np.flatnonzero(np.diff(xs)>1)+1);c=60
        best=min(runs,key=lambda r:0 if r[0]<=c<=r[-1] else min(abs(r[0]-c),abs(r[-1]-c)))
        out[y]=int(best[-1]-best[0]+1) if (best[0]<=c+8 and best[-1]>=c-8) else 0
    return out
if __name__=='__main__':
    R={v:im for v,d,im,m,reg in registered(sys.argv[1])}
    for v,cx in (('front',230),('q34',575)):
        pd=profile(art,cx);pm=profile(R[v],cx)
        print(v);print(' row  drawing model');[print(' ',y,pd[y],pm[y]) for y in pd]
