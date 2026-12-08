"""oc hem tag: lift the low front-side hem lobe (bind azimuth ~-60deg) toward the opposite side's height.
usage: oc_hem.py SRC OUT AMP_m CENTER_deg WIDTH_deg [BAND_m]"""
import sys;sys.path.insert(0,'.')
import numpy as np
from male.xcc_glb import GLB
src,out,A,c,s=sys.argv[1],sys.argv[2],*map(float,sys.argv[3:6]);band=float(sys.argv[6]) if len(sys.argv)>6 else .07
def ease(lo,hi,v):u=np.clip((v-lo)/(hi-lo),0,1);return u*u*(3-2*u)
b=GLB(src);pr=next(m for m in b.J['meshes'] if m['name']=='suit04_tee')['primitives'][0]
v=b.get(pr['attributes']['POSITION']).copy()
az=np.degrees(np.arctan2(v[:,0],v[:,2]));d=(az-c+180)%360-180
y0=.805;w=np.exp(-.5*(d/s)**2)*(1-ease(y0,y0+band,v[:,1]))
v[:,1]+=A*w
b.put(pr['attributes']['POSITION'],v.astype(np.float32));b.save(out)
print('moved',int((w>.01).sum()),'max',float((A*w).max()))
