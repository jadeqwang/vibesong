"""oc head tag: pitch the (rigid, Head-skinned) cap about a pivot near its front brim so the rear edge drops.
usage: oc_cap.py SRC OUT DEG [PIVOT_Z=front] [PIVOT_Y=low] [DY=0]  (positive DEG drops the back)"""
import sys;sys.path.insert(0,'.')
import numpy as np
from male.xcc_glb import GLB
a=sys.argv;src,out,deg=a[1],a[2],float(a[3])
b=GLB(src);pr=next(m for m in b.J['meshes'] if m['name']=='cap')['primitives'][0];A=pr['attributes']
v=b.get(A['POSITION']).astype(float);n=b.get(A['NORMAL']).astype(float)
pz=float(a[4]) if len(a)>4 else v[:,2].max();py=float(a[5]) if len(a)>5 else v[:,1].min()+.01;dy=float(a[6]) if len(a)>6 else 0
t=np.radians(deg);c,s=np.cos(t),np.sin(t)
# rotation about the x axis; +deg lowers points with z<pz (rear)
R=np.array([[1,0,0],[0,c,s],[0,-s,c]])
p=v-[0,py,pz];v2=p@R.T+[0,py,pz];v2[:,1]+=dy;n2=n@R.T
print('rear y',v[v[:,2]<-.12][:,1].min().round(4),'->',v2[v[:,2]<-.12][:,1].min().round(4),'front y',v[v[:,2]>.15][:,1].min().round(4),'->',v2[v[:,2]>.15][:,1].min().round(4))
b.put(A['POSITION'],v2.astype(np.float32));b.put(A['NORMAL'],n2.astype(np.float32));b.save(out)
