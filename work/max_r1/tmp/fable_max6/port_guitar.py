"""fm60g = am60 with fm60's shirt atlas and the same averaged normal pairs. Same UVs/topology required; no vertex moves."""
import sys,numpy as np
from ab_build import GLB,primitive
from ab_fabric import read,write,image_ref
std0,std1,gsrc,gdst=sys.argv[1:]
A=GLB(std0);B=GLB(std1);G=GLB(gsrc)
pa,pb,pg=[primitive(x,'MaxShirt') for x in (A,B,G)]
uva,uvg=A.get(pa['attributes']['TEXCOORD_0']),G.get(pg['attributes']['TEXCOORD_0'])
assert uva.shape==uvg.shape and np.array_equal(uva,uvg),'UVs differ'
print('faces',len(A.get(pa['indices']))//3,len(G.get(pg['indices']))//3,'(same vertices and UVs; atlas is transplanted)')
assert np.array_equal(read(A,image_ref(A,'MaxShirt')),read(G,image_ref(G,'MaxShirt'))),'base atlases differ'
Na,Nb=A.get(pa['attributes']['NORMAL']),B.get(pb['attributes']['NORMAL'])
ch=np.flatnonzero(abs(Na-Nb).max(1)>1e-7);Pb=B.get(pb['attributes']['POSITION'])
# pairs = changed vertices sharing a position
from scipy.spatial import cKDTree
t=cKDTree(Pb);N=G.get(pg['attributes']['NORMAL']).copy();N0=N.copy();pairs=set()
for v in ch:
    for w in t.query_ball_point(Pb[v],1e-5):
        if w!=v:pairs.add((min(v,w),max(v,w)))
pairs=np.array(sorted(pairs));i,j=pairs[:,0],pairs[:,1]
avg=N0[i]+N0[j];avg/=np.linalg.norm(avg,axis=1)[:,None];N[i]=avg;N[j]=avg;G.put(pg['attributes']['NORMAL'],N.astype(np.float32))
write(G,image_ref(G,'MaxShirt'),read(B,image_ref(B,'MaxShirt')));G.save(gdst)
Pg0=GLB(gsrc);Pg1=GLB(gdst)
print('normal pairs',len(pairs),'positions identical',np.array_equal(Pg0.get(pg['attributes']['POSITION']),Pg1.get(primitive(Pg1,'MaxShirt')['attributes']['POSITION'])))
