"""Shared: shirt components, rest positions, texel rasters."""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from ab_build import GLB,primitive
from ab_fabric import read,write,image_ref,raster
SLEEVE=(3,4,5,6); BODY=(0,1,2)  # back, front R(+x), front L(-x)
def load(path):
    g=GLB(path);pr=primitive(g,'MaxShirt');a=pr['attributes']
    P=g.get(a['POSITION']);F=g.get(pr['indices']).reshape(-1,3)
    _,L=connected_components(coo_matrix((np.ones(F.size),(F.ravel(),F[:,[1,2,0]].ravel())),shape=(len(P),len(P))),directed=False)
    # sanity: component labels match am50s numbering
    for k,(lo,hi) in {3:(.13,.36),4:(-.37,-.13),0:(-.16,.16)}.items():
        x=P[L==k,0];assert lo<x.min()+.02 and x.max()-.02<hi,(k,x.min(),x.max())
    return g,P,F,L
def texels(g,F,L,comps,n=2048,points=None):
    faces=np.flatnonzero(np.isin(L[F[:,0]],comps))
    X,M=raster(g,'MaxShirt',n,faces,points);return X,M
def posed(path,P):
    import json,trimesh
    from xmg_rig import Rig
    pose=json.load(open('../astra_body/audit/ab2/body_cam.json'))[0]['pose']
    r=Rig(path,meshes=['MaxShirt']);assert np.allclose(r.M['MaxShirt']['P'],P,atol=1e-6)
    return r.skin('MaxShirt',pose)
