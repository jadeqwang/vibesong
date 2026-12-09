"""Integrate source art area on the sleeve and distinguish turn-away from occlusion."""
from badge import HERE, Splice, MESH, j6, projection
from review import C,write_json
import cam
import cv2
import json
import numpy as np
from scipy.ndimage import map_coordinates

def run():
    g=Splice(str(HERE/'build/aj7_core_j1c.glb'))
    uv=g.attr(MESH,'TEXCOORD_0')*2048
    ids=np.flatnonzero((uv[:,1]>1023)&(uv[:,0]<1022))
    grid=ids[np.lexsort((uv[ids,0],np.round(uv[ids,1],2)))].reshape(64,80)
    points=g.attr(MESH,'POSITION')[grid]
    yy,xx=np.mgrid[1140:1480,4:1019]
    u,v=(xx-4)/1015,(yy-1024)/1019
    pos=np.stack([map_coordinates(points[:,:,i],[v*63,u*79],order=1,mode='nearest') for i in range(3)],-1).astype(float)
    x,y,gate=projection(pos,u)
    dv,du=np.gradient(pos,axis=(0,1))
    normal=np.cross(dv,du)
    if normal[160,0,0]<0: normal=-normal
    path=json.loads((j6.OPUS/'decals.json').read_text())['patch']['img']
    art=cv2.imread(path,-1)
    alpha=cv2.remap(art[:,:,3],(x*art.shape[1]-.5).astype('f'),(y*art.shape[0]-.5).astype('f'),cv2.INTER_LINEAR)/255
    xv,xu=np.gradient(x)
    yv,yu=np.gradient(y)
    weights=abs(xu*yv-xv*yu)*gate*alpha
    data={}
    for view in C.views:
        fr=(normal@cam.basis(cam.YAW[view])[2])>0
        xy,_=cam.project(pos.reshape(-1,3),view)
        xy[:,0]-=C.centers[C.views.index(view)]-224
        xy=np.rint(xy).astype(int)
        im=C.render(str(HERE/'audit/sleeve_id'),view).astype(int)
        mask=im[:,:,1]-np.maximum(im[:,:,0],im[:,:,2])>35
        mask=cv2.dilate(mask.astype('uint8'),np.ones((3,3),'uint8'))
        vis=mask[xy[:,1],xy[:,0]].reshape(u.shape)>0
        data[view]={label:round(float(weights[sel].sum()/weights.sum())*100,1) for label,sel in [('facing_pct',fr),('visible_pct',fr&vis)]}
    return dict(source_alpha=art[:,:,3].mean()/255,integrated_alpha=weights.sum(),views=data)

if __name__=='__main__':
    write_json(HERE/'audit/facing.json',run())
