"""Shallow spiral folds run over the two side faces of the bun."""
import numpy as np
import trimesh
from scipy.ndimage import gaussian_filter1d
from hair_geometry import unit,join,shellgrid

def coil(h):
    m=trimesh.Trimesh(h['V'],h['F'],process=False)
    centre=np.array([0.,1.604,-.084])
    t=np.linspace(0,1,104)
    phi=np.arange(24)*2*np.pi/24
    for side in [-1,1]:
        for i,(radius,begin,end,w) in enumerate([
            (.87,143,353,.0130),(.75,300,482,.0115),(.48,77,282,.0095)]):
            angle=np.radians(begin+7*side+(end-begin)*t)
            r=radius+.10*np.sin(np.pi*t)-.25*t
            d=unit(np.stack([side*np.sqrt(1-r**2),r*np.cos(angle),r*np.sin(angle)+.27*r*np.cos(angle)],1))
            loc,ix,_=m.ray.intersects_location(centre+.18*d,-d,multiple_hits=False)
            ixsort=np.argsort(ix)
            rad=np.interp(t,t[ix[ixsort]],((loc-centre)*d[ix]).sum(1)[ixsort])
            fade=np.sin(np.pi*t)**.68
            base=gaussian_filter1d(rad,5.2)+.0060*fade-.0048
            path=centre+d*base[:,None]
            tan=unit(np.gradient(path,axis=0));cross=unit(np.cross(d,tan));normal=unit(np.cross(tan,cross))
            # Lower both sides into the underlying ball so that the specular
            # streak describes a fold instead of tracing a tube.
            cp=np.cos(phi);sp=np.sin(phi)
            thick=.0042*sp-.0048*cp**2+.0011*cp
            pts=path[:,None]+(.008+fade)[:,None,None]*(w*cross[:,None]*cp[None,:,None]+normal[:,None]*thick[None,:,None])
            uv=np.stack(np.broadcast_arrays(.75+.20*cp,(.08+.78*t)[:,None]),axis=-1)
            ribbon=shellgrid(pts,np.gradient(pts,axis=0),uv)
            h=join(h,ribbon)
    return h
