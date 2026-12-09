"""Bake the turnaround's narrow sleeve topstitch onto the tee's existing UVs.

Geometry is sampled from oc02 so an independent sleeve-facing edit can reuse
the exact same texture delta. Distances are metres from the two open cuffs.
"""
import sys
from pathlib import Path
import cv2
import numpy as np
from scipy.ndimage import distance_transform_edt
from scipy.spatial import cKDTree
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from ac_fabric import GLB,image_for,put_image,raster

def bake(src,out,center=.017):
    baseline='../opus_c3/build/oc02.glb'
    b=GLB(baseline)
    p=next(m for m in b.J['meshes'] if m['name']=='suit04_tee')['primitives'][0]
    a=p['attributes'];v=b.get(a['POSITION']);uv=b.get(a['TEXCOORD_0'])
    f=b.get(p['indices']).reshape(-1,3)
    del b
    b=GLB(src)
    tex=image_for(b,'XCC_Tee');h,w=tex.shape[:2]
    _,iw=np.unique(np.round(v,6),axis=0,return_inverse=True);iw=iw.ravel()
    edges=f[:,[0,1,1,2,2,0]].reshape(-1,2)
    _,ie,ct=np.unique(np.sort(iw[edges],axis=1),axis=0,return_inverse=True,return_counts=True)
    edges=edges[(ct[ie.ravel()]==1)&(abs(v[edges[:,0],0])>.19)]
    assert len(edges)==160
    ts=np.linspace(0,1,25)[None,:,None]
    line=v[edges[:,0],None,:]*(1-ts)+v[edges[:,1],None,:]*ts
    tree=cKDTree(line.reshape(-1,3))
    # Rasterize once including all islands so padding is restricted to cuff UVs.
    tr,bar,_=raster(np.c_[uv*[w,h]-.5,np.zeros(len(v))],f,h,w)
    upper=(abs(v[f,0]).max(1)>.17)&(v[f,1].max(1)>1.09)
    y,x=np.where((tr>=0)&upper[tr])
    rest=(v[f[tr[y,x]]]*bar[y,x,:,None]).sum(1)
    d=tree.query(rest)[0]
    gauss=lambda c,s:np.exp(-.5*((d-c)/s)**2)
    # Small raised thread between two shallow cloth grooves. The near edge
    # makes a narrow shadow where the fabric folds back towards the arm.
    relief=-.20*gauss(center-.0028,.00115)+.21*gauss(center,.00105)-.14*gauss(center+.0028,.0010)
    relief-=.065*gauss(.0015,.0015)
    gain=np.ones((h,w),np.float32);gain[y,x]+=relief
    dist,ix=distance_transform_edt(tr<0,return_indices=True);pad=(dist>0)&(dist<=6)
    gain[pad]=gain[ix[0,pad],ix[1,pad]]
    new=np.clip(np.rint(tex*gain[:,:,None]),0,255).astype(np.uint8)
    put_image(b,'XCC_Tee',new);b.save(out)
    print('changed albedo texels',np.any(new!=tex,axis=2).sum())
if __name__=='__main__':bake(sys.argv[1],sys.argv[2],*[float(a) for a in sys.argv[3:]])
