"""Head silhouette lib: bind-pose projection of cap / hair / head skin into the four ac4z body cameras."""
import sys,json,cv2,numpy as np
sys.path.insert(0,'.')
from male.xcc_glb import GLB
from camlib import cam_axes,raster
from ac_measure import cam
SH=json.load(open('build/ac4z_body4.json'))
D=cv2.imread('/home/jade/Documents/vibesong/assets/concepts/charlie_turn_r1/body_turn.png')
def proj(V,i):
    s=SH[i];W,H=s['res'];k=H/s['ortho'];xa,ya=cam_axes(s['yaw'],s['pitch'],s['roll']);d=V-np.array(s['target'])
    return np.c_[W/2+k*(d@xa),H/2-k*(d@ya)]
def parts(b):
    out={}
    for m in b.J['meshes']:
        for j,p in enumerate(m['primitives']):
            if m['name'] in ('cap','fringe','CharlieRightCurlEnds') or (m['name']=='Body' and j==0):
                out[(m['name'],j)]=(b.get(p['attributes']['POSITION']).astype(float),b.get(p['indices']).reshape(-1,3))
    return out
def sil(P,i,keys=None):
    s=SH[i];W,H=s['res'];m=np.zeros((H,W),bool)
    for k,(V,F) in P.items():
        if keys and k[0] not in keys:continue
        if k[0]=='Body':F=F[(V[F][:,:,1]>1.25).all(1)]
        m|=raster(proj(V,i),F,(H,W))
    return m
def collar(i,C):
    r=np.where((C==2).any(1))[0];return int(r[0]) if len(r) else 228
def draw_mask(i):
    a,b=cam[i]['crop'];d=D[:,a:b];bg=(np.abs(d.astype(int)-d[5,5].astype(int)).max(2)>12)
    return bg
def render_mask(img):
    return (np.abs(img.astype(int)-img[5,5].astype(int)).max(2)>12)
