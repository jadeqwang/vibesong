"""Reseat the released e knot; bend its upper folds forward over the crown."""
from pathlib import Path
import json
import numpy as np
from scipy.ndimage import gaussian_filter1d
import trimesh
from hair_geometry import unit, join, shellgrid, subset

E = Path('../3d_opus_e/out')
DEFAULT = dict(forward=.012, down=.026, lean=.004, crest=.001, width=1.05, pull=.014, dome=.008)

def smooth(x):
    t = np.clip(x, 0, 1)
    return t*t*(3-2*t)

def knot(v, p):
    x,y,z = v.T
    t = smooth((y-1.598)/.072)
    crest = smooth((y-1.614)/.054)
    return np.column_stack((x*(p['width']+.14*t),
                            y-p['down']+p['crest']*crest,
                            z+p['forward']+p['lean']*t))

def gather(v, p):
    x,y,z = v.T
    # Pull the existing rear scalp toward the knot. Vanishes before the part,
    # the face-framing locks and the low, already hemmed nape.
    w = smooth((-z-.022)/.060)*np.exp(-(x/.084)**4)
    w *= smooth((y-1.425)/.087)*(1-smooth((y-1.555)/.066))
    crown = smooth((y-1.579)/.068)*np.exp(-((z+.003)/.073)**4)
    return v + np.c_[.11*x*crown, .006*w+p['dome']*crown, -p['pull']*w-.005*crown]

def transport(h, mask, deform, p):
    v = h['V'][mask]
    delta = 1.e-6
    jac = np.stack([(deform(v+delta*axis,p)-deform(v-delta*axis,p))/(2*delta)
                    for axis in np.eye(3)], axis=-1)
    h['V'][mask] = deform(v,p)
    h['flow'][mask] = unit((jac @ h['flow'][mask,:,None])[:,:,0])
    h['N'][mask] = unit(np.linalg.solve(jac.transpose(0,2,1),h['N'][mask,:,None])[:,:,0])

def sweep_cards(h, p):
    v, f = h['V'], h['F']
    scalp = trimesh.Trimesh(v, f[(h['region'][f]!=4).all(1)],process=False)
    # Drape each elliptical lock against the real nape/side surface along
    # horizontal rays, then tuck its upper end into the lower-front knot.
    u=np.linspace(0,1,68)
    phi=np.arange(12)*2*np.pi/12
    origin=np.tile([0.,0.,.009],(len(u),1))
    for i,angle in enumerate([-88,-77,-65,-52,-39,-27,-14,-2,12,25,39,53,66,78,89]):
        a = np.radians(angle)
        phase = i*1.73
        start = 1.438+.039*abs(np.sin(a))+.003*np.sin(phase)
        y = start + (1.553+.008*abs(np.sin(a))-start)*u
        az = a*(1-.5*smooth(u)) + .055*np.sin(np.pi*u+phase)
        az += .08*np.sin(np.pi*u)
        direction=np.c_[np.sin(az),np.zeros(len(u)),-np.cos(az)]
        origin[:,1]=y
        loc,idx,_=scalp.ray.intersects_location(origin+.22*direction,-direction,multiple_hits=False)
        if len(idx)<len(u)*.8: raise ValueError((angle,len(idx)))
        radii=np.empty(len(idx));radii[:]=np.sum((loc-origin[idx])*direction[idx],axis=1)
        order=np.argsort(idx)
        radius=gaussian_filter1d(np.interp(u,u[idx[order]],radii[order]),3)
        path=origin+radius[:,None]*direction
        end=np.array([.047*np.sin(a*.68),1.564+.009*abs(np.sin(a)), -.104+.018*abs(np.sin(a))])
        path+=(end-path[-1])*smooth((u-.66)/.34)[:,None]
        path+=direction*(-.0045+.0045*np.sin(np.pi*u)**.85)[:,None]
        tan=unit(np.gradient(path,axis=0))
        across=unit(np.cross(direction,tan))
        norm=unit(np.cross(tan,across))
        fade=.025+np.sin(np.pi*u)**.68
        width=.0032+.0013*(1+np.sin(phase))/2
        rail=path[:,None]+fade[:,None,None]*(width*across[:,None]*np.cos(phi)[None,:,None]+.0018*norm[:,None]*np.sin(phi)[None,:,None])
        uv=np.stack(np.broadcast_arrays(.73+.14*np.cos(phi),(.10+.78*u)[:,None]),axis=-1)
        card=shellgrid(rail,np.gradient(rail,axis=0),uv)
        card['region'][:]=1
        h=join(h,card)
    return h

def crown_return(h):
    # The upper folded fringe of d has the approved frontal silhouette. Carry it
    # along the rear crown, dropping its cut edge inside the gathered hair.
    d=dict(np.load(E/'hair_d.npz')); f=d['F']
    f=f[(d['region'][f]==4).all(1)&(d['V'][f,1].min(1)>1.590)]
    lock=subset(d,f)
    def drape(v, p):
        x,y,z=v.T
        t=smooth((y-1.593)/.065)
        # Narrow the low section into the physical junction. The highest
        # fold is directly supported by the scalp even at the outer sides.
        return np.c_[x*(.84+.16*t),y-.005-.006*(1-t),
                     .80*(z+.062)-.062+.052*(.65+.35*t)]
    transport(lock,np.ones(len(lock['V']),bool),drape,{})
    lock['region'][:]=1
    return join(h,lock)

def make(p):
    h=dict(np.load(E/'hair_e.npz'))
    knot_mask=h['region']==4
    transport(h,knot_mask,knot,p)
    transport(h,~knot_mask,gather,p)
    return crown_return(sweep_cards(h,p))

if __name__=='__main__':
    import sys
    p={**DEFAULT,**{s.split('=')[0]:float(s.split('=')[1]) for s in sys.argv[1:]}}
    h=make(p)
    np.savez('out/hair_f.npz',**h)
    Path('out/hair_f_knot.json').write_text(json.dumps(dict(tilt=0,params=p,cy=1.582-p['down'],cz=-.118+p['forward']),indent=2))
