"""Grade ringlets in object space, preserving a smooth neighborhood around hair/skin boundaries."""
import sys
from pathlib import Path
import cv2
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt
from ac_fabric import image_for,put_image,raster
from male.xcc_glb import GLB
from tiles import indices

def linear(v):
    u=v.astype(float)/255
    return np.where(u<.04045,u/12.92,((u+.055)/1.055)**2.4)
def point_cloud():
    points=[]
    for sh,bad in indices('ac46'):
        n=sh['name'];is_body=n.startswith('xcc_')
        src=cv2.imread(str(Path('tmp/xyz')/(n+'.png')))
        if is_body:
            lo,hi=[cv2.imread(str(Path('tmp/tiles')/f'{n}_{i}.png')) for i in [0,1]]
        else:
            lo,hi=[cv2.imread(str(Path('tmp/uvflat')/f'{n}{i}.png')) for i in [0,1]]
        if any(v is None for v in [src,lo,hi]):continue
        m=cv2.dilate(bad.astype('uint8'),np.ones((5,5),np.uint8)).astype(bool)
        a,b,c=[linear(im[m,::-1]) for im in [lo,hi,src]]
        alpha=b-a
        ok=alpha.min(1)>.15
        coords=(c[ok]-a[ok])/alpha[ok]*[.36,.31,.36]+[-.18,1.34,-.18]
        points.append(coords)
    points=np.vstack(points)
    return points
def ease(a,b,v):
    s=np.clip((v-a)/(b-a),0,1)
    return s*s*(3-2*s)
def build(out):
    b=GLB('build/oc02.glb')
    old=image_for(b,'Charlie_Ringlets');h,w=old.shape[:2]
    p=next(m for m in b.J['meshes'] if m['name']=='fringe')['primitives'][0]
    pos=b.get(p['attributes']['POSITION'])
    uv=b.get(p['attributes']['TEXCOORD_0'])
    tri=b.get(p['indices']).reshape(-1,3)
    tid,bary,_=raster(np.c_[uv*[w,h]-.5,np.zeros(len(uv))],tri,h,w)
    hit=tid>=0
    q=np.einsum('nk,nkj->nj',bary[hit],pos[tri[tid[hit]]])
    cloud=point_cloud();print('XYZ samples',len(cloud),'extents',cloud.min(0),cloud.max(0))
    tree=cKDTree(cloud)
    nearest=tree.query(q,workers=1)[0]
    x,y,z=q.T
    # Keep the loose lateral ends, the hairline, and the nape transition unchanged.
    region=ease(.066,.11,-z)*(1-ease(.065,.102,abs(x)))*ease(1.402,1.425,y)
    region*=ease(.013,.027,nearest)
    weight=np.zeros((h,w),np.float32);weight[hit]=region
    padding=distance_transform_edt(~hit,return_distances=False,return_indices=True)
    weight=weight[tuple(padding)]
    tex=old.astype(np.float32)
    tex+=20.5*np.sqrt(tex/28.)*weight[:,:,None]
    put_image(b,'Charlie_Ringlets',np.clip(tex+.5,0,255).astype('uint8'))
    b.save(out)
if __name__=='__main__':build(sys.argv[1])
