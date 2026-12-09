"""Build separate tapered, skinned rear locks along the curl arcs in the turnaround."""
import json

import cv2
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
from scipy.spatial import cKDTree

from raster import raster
from ac_measure import cam
from camlib import cam_axes
from glbappend import append
from male.xcc_glb import GLB

# Root, outer turn, returning tip of each lock, in back drawing pixels.
arcs = [
 (4.9, [(161,150),(157,156),(157,162),(160,167),(165,169)]),
 (5.7, [(177,153),(170,158),(167,164),(170,168),(176,167),(181,162)]),
 (6.1, [(188,154),(183,161),(179,167),(174,172),(168,172)]),
 (5.4, [(202,155),(197,161),(193,168),(194,175),(200,178),(205,175)]),
 (5.6, [(213,154),(213,161),(217,166),(224,170),(230,167)]),
 (4.7, [(235,152),(233,158),(229,163),(223,164)]),
 (4.2, [(171,173),(168,179),(163,183),(158,181)]),
 (5.2, [(187,173),(181,179),(179,185),(181,188),(187,186)]),
 (4.6, [(201,177),(198,182),(199,188),(205,191)]),
 (5.0, [(219,175),(215,181),(217,186),(222,188),(227,185)]),
 (4.4, [(235,174),(234,181),(230,185)]),
 (4.5, [(173,188),(169,193),(168,197),(171,199),(175,197)]),
 (4.6, [(186,189),(181,194),(181,200),(185,204),(188,200)]),
 (4.0, [(198,191),(194,196),(194,202),(198,206),(201,203)]),
 (4.6, [(212,190),(208,194),(209,200),(213,205),(216,201)]),
 (4.0, [(224,188),(225,192),(224,197),(220,200)]),
]
shot = next(s for s in json.load(open('build/oc5u_views.json')) if s['name']=='xcc_body_p3')
width,height=shot['res']
scale=height/shot['ortho']
xa,ya=cam_axes(shot['yaw'],shot['pitch'],shot['roll'])
za=np.cross(xa,ya)
src='build/oc5u.glb'
b=GLB(src)
p=next(m for m in b.J['meshes'] if m['name']=='fringe')['primitives'][0]
def attr(k): return b.get(p['attributes'][k])
pos=attr('POSITION'); tri=b.get(p['indices']).reshape(-1,3)
d=pos-shot['target']
coords=np.c_[width/2+scale*(d@xa)-.5,height/2-scale*(d@ya)-.5,d@za]
tid,_,depth=raster(coords,tri,height,width)
near=distance_transform_edt(tid<0,return_indices=True,return_distances=False)
depth=gaussian_filter(depth[tuple(near)],1.5)

# Albedo comes exclusively from dark drawn hair samples. Extend its edge colours
# into the UV gutter, including around the cap/ear/neck transitions.
lo,hi=cam[3]['crop']
drawing=cv2.imread('../../../../assets/concepts/charlie_turn_r1/body_turn.png')[:,lo:hi]
lab=cv2.cvtColor(drawing,cv2.COLOR_BGR2LAB)
band=np.zeros((height,width),np.uint8)
cv2.fillPoly(band,[np.array([(151,148),(167,150),(181,155),(209,155),(234,149),(242,152),
 (238,175),(231,190),(222,202),(212,207),(195,209),(181,208),(168,202),(158,186),(151,168)])],1)
safe=(lab[:,:,0]<68)&(band>0)&(lab[:,:,1]<142)
near=distance_transform_edt(~safe,return_indices=True,return_distances=False)
tex=drawing[tuple(near)][138:214,144:246].copy()
# Sample the skinned substrate nearest each lock so it follows the original groom.
tree=cKDTree(pos)
all_v=[];all_f=[];all_n=[];all_uv=[]
for lock,(radius,points) in enumerate(arcs):
    xy=np.array(points)
    stations=np.r_[0,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]
    t=np.linspace(0,1,25)
    path=PchipInterpolator(stations/stations[-1],xy,axis=0)(t)
    tangent=np.gradient(path,axis=0)
    tangent/=np.linalg.norm(tangent,axis=1,keepdims=True)
    across=np.stack([-tangent[:,1],tangent[:,0]],axis=1)
    center=map_coordinates(depth,path[:,::-1].T,order=1)
    # Bury the root and twist a rounded, tapering tip out of the substrate.
    center+=.0006+.0028*np.sin(t*np.pi)-.006*np.exp(-t*10)
    rad=radius*(.15+.85*np.sin(np.pi*t)**.55)
    ring=np.linspace(0,2*np.pi,12,endpoint=False)
    uvpx=path[:,None,:]+rad[:,None,None]*across[:,None,:]*np.cos(ring)[None,:,None]
    z=center[:,None]+.60*rad[:,None]/scale*np.sin(ring)
    u,v=uvpx.transpose(2,0,1)
    world=np.asarray(shot['target'])+((u+.5-width/2)/scale)[:,:,None]*xa+((height/2-v-.5)/scale)[:,:,None]*ya+z[:,:,None]*za
    norm=-np.cross(np.gradient(world,axis=0),np.roll(world,-1,axis=1)-np.roll(world,1,axis=1))
    outward=world-world.mean(1,keepdims=True)
    if np.sum(norm*outward)<0: norm=-norm
    norm/=np.maximum(1e-10,np.linalg.norm(norm,axis=2,keepdims=True))
    vertices=world.reshape(-1,3)
    normals=norm.reshape(-1,3)
    faces=[]
    for i in range(len(t)-1):
        for j in range(len(ring)):
            a=i*len(ring)+j; c=i*len(ring)+(j+1)%len(ring)
            faces.extend([[a,c,c+len(ring)],[a,c+len(ring),a+len(ring)]])
    faces=np.array(faces)
    raw=np.cross(vertices[faces[:,1]]-vertices[faces[:,0]],vertices[faces[:,2]]-vertices[faces[:,0]])
    if (raw*normals[faces[:,0]]).sum()<0: faces=faces[:,::-1]
    all_f.append(faces+sum(map(len,all_v)))
    all_v.append(vertices);all_n.append(normals)
    all_uv.append((uvpx.reshape(-1,2)-[144,138]+.5)/[102,76])
v=np.vstack(all_v);idx=tree.query(v)[1]
mesh=dict(name='CharlieNapeRinglets',V=v,F=np.vstack(all_f),N=np.vstack(all_n),J=attr('JOINTS_0')[idx],
 W=attr('WEIGHTS_0')[idx],UV=np.vstack(all_uv),material=dict(name='JadeEyePaint_CharlieNape',tex=0,doubleSided=True,
 pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.92)))
print('Locks, vertices, triangles',len(arcs),len(v),len(mesh['F']))
del b
append(src,'build/ac62.glb',[mesh],[('NapeHair',cv2.imencode('.png',tex)[1].tobytes())])
