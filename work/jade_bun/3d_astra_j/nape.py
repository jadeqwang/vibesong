"""Tapering lower locks follow the actual nape surface and curl into the gathering."""
import numpy as np
import trimesh
from scipy.ndimage import gaussian_filter1d
from hair_geometry import unit,join,shellgrid
from lib3d import GLB, CORE, load_mesh

def finish_nape(h):
    bv,bf=load_mesh(GLB(CORE),'Body')
    bf=bf[bv[bf][:,:,1].min(1)>1.30]
    hair=trimesh.Trimesh(h['V'],h['F'],process=False)
    head=trimesh.Trimesh(bv,bf,process=False)
    t=np.linspace(0,1,89)
    phi=np.arange(18)*2*np.pi/18
    for i,theta in enumerate(np.linspace(-.78,.78,11)):
        phase=i*1.7
        lo=1.410+.029*abs(np.sin(theta))+.004*np.sin(phase)
        y=lo+(1.562-lo)*t
        az=theta*(.83+.32*np.sin(np.pi*t)-.25*t)+.09*np.sin(t*4.1+phase)
        d=np.stack([np.sin(az),np.zeros_like(t),-np.cos(az)],axis=1)
        origin=np.stack([np.zeros_like(t),y,np.full_like(t,.013)],axis=1)
        radii=np.zeros_like(t)
        for mesh in (head,hair):
            loc,ix,_=mesh.ray.intersects_location(origin+.20*d,-d,multiple_hits=False)
            radii[ix]=np.maximum(radii[ix],((loc-origin[ix])*d[ix]).sum(1))
        valid=radii>.02
        radii=gaussian_filter1d(np.interp(t,t[valid],radii[valid]),2.8)
        taper=np.sin(np.pi*t)**.70
        path=origin+d*(radii-.001-.006*t**4)[:,None]
        tan=unit(np.gradient(path,axis=0)); side=unit(np.cross(d,tan))
        norm=unit(np.cross(tan,side))
        w=.0045+.0014*np.sin(phase)
        pts=path[:,None]+(.009+taper)[:,None,None]*(w*side[:,None]*np.cos(phi)[None,:,None]+.0023*norm[:,None]*np.sin(phi)[None,:,None])
        uv=np.stack(np.broadcast_arrays(.74+.17*np.cos(phi),(.11+.76*t)[:,None]),axis=-1)
        lock=shellgrid(pts,np.gradient(pts,axis=0),uv);lock['region'][:]=1
        h=join(h,lock)
    return h
