"""Solid crown underlay and tapered side locks draped from the part into the knot."""
import numpy as np
import trimesh
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from hair_geometry import shellgrid, join, unit

def shoulder():
    z = np.linspace(.052,-.118,94)
    knots=[-.118,-.100,-.080,-.060,-.044,-.026,-.008,.012,.031,.052]
    height=PchipInterpolator(knots,[1.607,1.631,1.659,1.659,1.642,1.642,1.642,1.640,1.631,1.601])(z)
    width=PchipInterpolator(knots,[.028,.046,.059,.065,.070,.074,.078,.080,.076,.064])(z)
    ang=np.arange(80)*2*np.pi/80
    x=width[:,None]*np.sin(ang)
    root=1.552
    y=root+(height-root)[:,None]*np.cos(ang)
    points=np.stack([x,y,np.broadcast_to(z[:,None],x.shape)],axis=-1)
    uv=np.stack(np.broadcast_arrays(.73+.2*np.cos(3*ang)[None,:],np.linspace(.1,.9,len(z))[:,None]),axis=-1)
    cap=shellgrid(points,np.gradient(points,axis=0),uv)
    cap['region'][:]=1
    return cap

def comb(h):
    h=join(h,shoulder())
    v,f=h['V'],h['F']
    skin=trimesh.Trimesh(v,f[(h['region'][f]!=3).all(1)],process=False)
    t=np.linspace(0,1,86)
    phi=np.arange(16)*2*np.pi/16
    for sign in [-1,1]:
        for i in range(4):
            # Each lane travels around the dome, then converges into the whorl.
            theta=.25+.23*i + (.32+.04*i)*np.sin(t*np.pi) + (.42-.06*i)*t
            normal=np.stack([sign*np.sin(theta),np.cos(theta),np.zeros_like(t)],1)
            z=(.010+.005*i)*(1-t)-(.105+.002*i)*t
            origin=np.c_[np.zeros_like(t),1.518+.042*t,z]
            loc,ids,_=skin.ray.intersects_location(origin+.23*normal,-normal,multiple_hits=False)
            order=np.argsort(ids)
            radii=np.einsum('ij,ij->i',loc-origin[ids],normal[ids])
            r=gaussian_filter1d(np.interp(t,t[ids[order]],radii[order]),2.8)
            taper=np.sin(np.pi*t)**.66
            path=origin+normal*(r-.009+.008*taper)[:,None]
            tangent=unit(np.gradient(path,axis=0))
            across=unit(np.cross(normal,tangent))
            up=unit(np.cross(tangent,across))
            width=(.0075+.001*np.sin(i*2.2+sign))*(.025+taper)
            thick=.003*(.025+taper)
            points=path[:,None]+(width[:,None,None]*across[:,None]*np.cos(phi)[None,:,None]
                         +thick[:,None,None]*up[:,None]*np.sin(phi)[None,:,None])
            uv=np.stack(np.broadcast_arrays(.76+.16*np.cos(phi)[None,:],(.1+.78*t)[:,None]),axis=-1)
            lock=shellgrid(points,np.gradient(points,axis=0),uv); lock['region'][:]=1
            h=join(h,lock)
    return h

def back_turns(h):
    """Wind three tapered outer locks around the actual rear surface."""
    v,f=h['V'],h['F']
    knot=trimesh.Trimesh(v,f[(h['region'][f]==4).all(1)],process=False)
    t=np.linspace(0,1,90)
    phi=np.arange(18)*2*np.pi/18
    for angle,swing,half_width in [(14,103,.013),(147,109,.011),(267,95,.012)]:
        phase=np.radians(angle+swing*t)
        radius=.79-.62*t+.12*np.sin(np.pi*t)
        x=.068*radius*np.cos(phase)
        y=1.578+.072*radius*np.sin(phase)
        origin=np.c_[x,y,np.full_like(x,-.24)]
        points,idx,_=knot.ray.intersects_location(origin,np.tile([0.,0.,1.],(len(t),1)),multiple_hits=False)
        order=np.argsort(idx)
        z=gaussian_filter1d(np.interp(t,t[idx[order]],points[order,2]),2.3)
        ease=np.sin(np.pi*t)**.7
        path=np.c_[x,y,z+.005-.008*ease]
        tangent=unit(np.gradient(path,axis=0))
        across=unit(np.cross([0.,0.,-1.],tangent))
        up=unit(np.cross(tangent,across))
        rail=path[:,None]+(.02+ease)[:,None,None]*(half_width*across[:,None]*np.cos(phi)[None,:,None]
                        +.0045*up[:,None]*np.sin(phi)[None,:,None])
        uv=np.stack(np.broadcast_arrays(.77+.15*np.cos(phi)[None,:],(.1+.77*t)[:,None]),axis=-1)
        lock=shellgrid(rail,np.gradient(rail,axis=0),uv)
        lock['region'][:]=4
        h=join(h,lock)
    return h
