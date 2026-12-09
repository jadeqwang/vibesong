"""Protect the rear winding from superimposed side folds and finish the short nape wisps."""
import numpy as np
from scipy.ndimage import distance_transform_edt,gaussian_filter
from scipy.interpolate import RegularGridInterpolator
import trimesh
from hair_geometry import unit, shellgrid, join
from lib3d import GLB,CORE,load_mesh

def tuck_under_knot(h,knot):
    # Sample the original wrap in character XY coordinates. The visible
    # parts of added coils are inset only where they overlap its surface.
    m=trimesh.Trimesh(knot['V'],knot['F'],process=False)
    x=np.arange(-.09,.091,.0015);y=np.arange(1.515,1.700,.0015)
    xx,yy=np.meshgrid(x,y,indexing='ij')
    o=np.c_[xx.ravel(),yy.ravel(),np.full(xx.size,-.25)]
    z=np.full(xx.size,np.nan)
    for start in range(0,len(o),240):
        q=o[start:start+240]; loc,ix,_=m.ray.intersects_location(q,np.tile([0.,0.,1.],(len(q),1)),multiple_hits=False)
        if len(ix):
            z[ix+start]=loc[:,2]
    z=z.reshape(xx.shape); hits=np.isfinite(z)
    nearest=distance_transform_edt(~hits,return_distances=False,return_indices=True)
    filled=gaussian_filter(z[tuple(nearest)],1.45)
    interp=RegularGridInterpolator((x,y),filled,bounds_error=False,fill_value=-.19)
    coverage=RegularGridInterpolator((x,y),gaussian_filter(hits.astype(float),2.5),bounds_error=False,fill_value=0.)
    v=h['V'][len(knot['V']):]
    cap=interp(v[:,:2])+.007
    move=np.maximum(cap-v[:,2],0)*coverage(v[:,:2])
    v[:,2]+=move
    return h

def neck_wisps(h):
    # Three groups of tapering hairs curl from the turned-under hem onto the
    # neck. Their tips cover only the middle nape, away from the pinna.
    b,bf=load_mesh(GLB(CORE),'Body')
    head=trimesh.Trimesh(b,bf[b[bf][:,:,1].min(1)>1.27],process=False)
    hair=trimesh.Trimesh(h['V'],h['F'],process=False)
    t=np.linspace(0,1,52);phi=np.arange(12)*2*np.pi/12
    for i,(x0,x1,low) in enumerate([(-.030,-.017,1.408),(-.005,.010,1.403),(.029,.020,1.411)]):
        for j in range(2):
            x=x0+(x1-x0)*t+(.004 if i%2 else -.004)*np.sin(np.pi*t)+.0015*j*t
            y=1.440+(low+.002*j-1.440)*t
            o=np.stack([x,y,np.full_like(t,-.20)],1);d=np.tile([0.,0.,1.],(len(t),1))
            depth=np.full_like(t,-.05)
            for m in [head,hair]:
                pt,ix,_=m.ray.intersects_location(o,d,multiple_hits=False)
                if len(ix):
                    depth[ix]=np.minimum(depth[ix],pt[:,2])
            depth=gaussian_filter(depth,2.6)
            path=np.c_[x,y,depth+.004*(1-t)**2-.0015*np.sin(np.pi*t)]
            tan=unit(np.gradient(path,axis=0));side=unit(np.cross([0.,0.,-1.],tan));n=unit(np.cross(tan,side))
            taper=.015+np.sin(np.pi*t)**.74
            pts=path[:,None]+taper[:,None,None]*((.0023 if j==0 else .0011)*side[:,None]*np.cos(phi)[None,:,None]+.00065*n[:,None]*np.sin(phi)[None,:,None])
            uv=np.stack(np.broadcast_arrays(.74+.13*np.cos(phi),(.12+.74*t)[:,None]),axis=-1)
            lock=shellgrid(pts,np.gradient(pts,axis=0),uv);lock['region'][:]=1
            h=join(h,lock)
    return h
