"""Loose curling strands draped over the upper and rear surfaces of the real knot."""
import numpy as np
import trimesh
from scipy.ndimage import gaussian_filter1d
from hair_geometry import shellgrid,unit,join

def add_wisps(h):
    mesh=trimesh.Trimesh(h['V'],h['F'],process=False)
    centre=np.array([0.,1.609,-.083])
    t=np.linspace(0,1,90)
    phi=2*np.pi*np.arange(10)/10
    # The turns return into the same ball at each end, behind the pencils.
    for index,(begin,finish,side,height,across) in enumerate([
        (-104,7,-.15,.016,False),(-7,61,.15,.013,False),
        (-165,-77,.24,.009,False),(-57,39,.16,.008,True)]):
        angle=np.deg2rad(begin+(finish-begin)*t)
        lateral=side+.12*np.sin(np.pi*1.6*t+index)
        d=unit(np.stack([lateral,np.cos(angle),np.sin(angle)],axis=1))
        if across:d=d[:,[2,1,0]]
        loc,ix,_=mesh.ray.intersects_location(centre+.18*d,-d,multiple_hits=False)
        order=np.argsort(ix)
        rad=np.interp(t,t[ix[order]],((loc-centre)*d[ix]).sum(1)[order])
        # Carry the little strays in threes, with the two fine strands
        # falling away from the main one as the curl leaves the bun.
        for strand,width in enumerate([.00135,.00072,.00044]):
            taper=np.sin(np.pi*t)**.72
            relief=(height+.0018*strand)*taper-.0045+.0008*strand*np.sin(2*np.pi*t)
            path=centre+d*(gaussian_filter1d(rad,5.5)+relief)[:,None]
            path[:,0]+=(strand-1)*.0022*taper
            tan=unit(np.gradient(path,axis=0))
            cross=unit(np.cross(d,tan));norm=unit(np.cross(tan,cross))
            pts=path[:,None]+(.015+taper)[:,None,None]*width*(cross[:,None]*np.cos(phi)[None,:,None]+.50*norm[:,None]*np.sin(phi)[None,:,None])
            uv=np.stack(np.broadcast_arrays(.73+.12*np.cos(phi),(.1+.8*t)[:,None]),axis=-1)
            w=shellgrid(pts,np.gradient(pts,axis=0),uv)
            h=join(h,w)
    return h
