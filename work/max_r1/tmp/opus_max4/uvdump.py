import sys,cv2,numpy as np
from ab_build import GLB,primitive
from ab_fabric import read,image_ref,raster
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
g=GLB(sys.argv[1]);pr=primitive(g,'MaxShirt');a=pr['attributes']
P=g.get(a['POSITION']);uv=g.get(a['TEXCOORD_0']);F=g.get(pr['indices']).reshape(-1,3)
n_,L=connected_components(coo_matrix((np.ones(F.size),(F.ravel(),F[:,[1,2,0]].ravel())),shape=(len(P),len(P))),directed=False)
tex=read(g,image_ref(g,'MaxShirt'));n=len(tex);print('verts',len(P),'faces',len(F),'comps',n_,'tex',tex.shape)
for k in range(n_):
    s=L==k;x=P[s]
    if s.sum()>20:print(k,s.sum(),'x',x[:,0].min().round(3),x[:,0].max().round(3),'y',x[:,1].min().round(3),x[:,1].max().round(3),'z',x[:,2].min().round(3),x[:,2].max().round(3),'uv',uv[s].min(0).round(3),uv[s].max(0).round(3))
cv2.imwrite(sys.argv[2]+'_tex.jpg',tex)
ov=tex.copy()
rng=np.random.default_rng(0);cols=rng.integers(40,255,(n_,3))
for f in F:
    cv2.polylines(ov,[np.round(uv[f]*n*4).astype(np.int32)],True,tuple(int(c) for c in cols[L[f[0]]]),1,shift=2)
cv2.imwrite(sys.argv[2]+'_uv.jpg',cv2.resize(ov,(1024,1024),interpolation=cv2.INTER_AREA))
