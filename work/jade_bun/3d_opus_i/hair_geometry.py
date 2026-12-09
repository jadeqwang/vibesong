"""Mesh operations for the seated Hunyuan updo."""
import numpy as np
import trimesh
from scipy.interpolate import CubicSpline

def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)

def subset(h, faces):
    used, indices = np.unique(faces, return_inverse=True)
    return {k: indices.reshape(-1, 3) if k == 'F' else h[k][used].copy() for k in h}

def join(a, b):
    return {k: np.concatenate([a[k], b[k] + len(a['V']) if k == 'F' else b[k]]) for k in a}

def shellgrid(points, flow, uv):
    rows, cols, _ = points.shape
    a = np.arange((rows - 1) * cols).reshape(-1, cols)
    b = np.roll(a,-1, axis=1)
    faces = np.stack([a,b,a+cols,b,b+cols,a+cols],axis=-1).reshape(-1,3)
    v = points.reshape(-1,3)
    mesh = trimesh.Trimesh(v, faces, process=False)
    if mesh.volume < 0:
        mesh.invert()
    n = mesh.vertex_normals.copy()
    tangent = flow.reshape(-1,3)
    return dict(V=v,F=mesh.faces,N=n,flow=unit(tangent-n*(tangent*n).sum(1)[:,None]),
                UV=uv.reshape(-1,2),region=np.full(len(v),4))

def lifted_loop(centre, size, guides, width, thick):
    # Interpolate loose pieces in local head space. Endpoints tuck under adjoining locks.
    g=np.array(guides)*.001
    length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(g,axis=0),axis=1))]
    u=np.linspace(0,1,85)
    c=CubicSpline(length/length[-1],g,axis=0)(u)+centre
    tangent=unit(np.gradient(c,axis=0))
    n=unit((c-centre)/size**2)
    across=unit(np.cross(n,tangent)); n=unit(np.cross(tangent,across))
    phi=np.arange(18)*2*np.pi/18
    profile=.012+np.sin(np.pi*u)**.65
    rail=c[:,None]+profile[:,None,None]*(across[:,None]*width*np.cos(phi)[None,:,None]+n[:,None]*thick*np.sin(phi)[None,:,None])
    uv=np.stack(np.broadcast_arrays(.76+.14*np.cos(phi)[None,:],.1+.72*u[:,None]),axis=-1)
    return shellgrid(rail,np.gradient(rail,axis=0),uv)

def taper_locks(h):
    v=h['V']; x,y,z=v.T.copy()
    side=(h['region']==3)&(abs(x)>.045)&(z>-.025)
    fade=np.clip((1.514-y)/.061,0,1)*side
    tip=np.clip((1.422-y)/.069,0,1)*side
    # Gently squeeze in depth, then bend the last centimetre back toward the nape.
    v[:,2]+=-.017*fade-.39*(z-.070)*fade-.026*tip**2+.004*tip**5
    v[:,0]-=np.sign(x)*(.008*tip**2+.55*(abs(x)-.070)*tip)
    v[:,1]-=.013*tip**1.3
    moved=fade>0
    mesh=trimesh.Trimesh(v,h['F'],process=False)
    n=mesh.vertex_normals[moved].copy()
    n*=np.sign((n*h['N'][moved]).sum(1,keepdims=True)+1e-10)
    h['N'][moved]=n
    h['flow'][moved]=unit(h['flow'][moved]-n*(n*h['flow'][moved]).sum(1,keepdims=True))
    return h
