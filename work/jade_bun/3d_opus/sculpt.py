"""Deform the final Opus cage. All distances are bind-space metres."""
import argparse
import numpy as np
import trimesh

def smooth(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1)
    return t*t*(3-2*t)

def warp(v, angle, forward, width, lock):
    x, y, z = v.T
    rear = smooth(.048, .120, -z + .55*(y-1.55)) * smooth(1.437, 1.502, y)
    a = np.radians(angle) * rear
    yz = y - 1.519
    zz = z + .002
    out = v.copy()
    out[:, 1] = 1.519 + np.cos(a)*yz - np.sin(a)*zz
    out[:, 2] = -.002 + np.sin(a)*yz + np.cos(a)*zz + forward*rear
    out[:, 0] += x*width*rear
    # Roll the outer layers down the posterior face of the coil and lift its
    # narrower forward whorl. This shows a mound over the part while leaving
    # some mass at ear height in the oblique and back cameras.
    front_whorl=smooth(-.110,-.045,out[:,2])*(1-smooth(.028,.065,np.abs(x)))
    upper=smooth(1.594,1.653,out[:,1])
    back=smooth(.065,.133,-out[:,2])
    out[:,1]+=rear*(.006*front_whorl*upper-.020*back-.008*smooth(.020,.057,np.abs(x))*upper)
    out[:,0]+=x*rear*(.23*(1-upper)*back-.11*upper)


    # The continuous temple sweeps cover the original clamped edges.
    horn=smooth(.100,.124,np.abs(x))*(1-smooth(.005,.017,np.abs(y-1.48)))*smooth(.018,.05,z)
    out[:,0]-=np.sign(x)*.009*horn
    out[:,1]-=.008*horn

    # Broaden the swept cheek sections progressively, then sweep their tips
    # down and back along the jaw. The forehead arch is outside these weights.
    side = smooth(.025,.058,np.abs(x)) * smooth(-.003,.035,z)
    lower = side*(1-smooth(1.463,1.485,y))
    pivot = .074-.008*(1-smooth(1.373,1.402,y))
    out[:,0] += np.sign(x)*lock*lower*(.002 + .46*(np.abs(x)-pivot))
    out[:,1] -= lock*lower*.019*(1-smooth(1.366,1.467,y))
    out[:,2] -= lock*lower*.026*(1-smooth(1.373,1.466,y))
    return out

if __name__ == '__main__':
    p=argparse.ArgumentParser()
    for k,d in [('angle',17.),('forward',.037),('width',.075),('lock',1.)]: p.add_argument('--'+k,type=float,default=d)
    p.add_argument('output'); a=p.parse_args()
    h=dict(np.load('../3d/out/hair_fit_e.npz'))
    h.pop('sd')  # This was the distance to the head before deformation.
    v=h['V']; new=warp(v,a.angle,a.forward,a.width,a.lock)
    # Recompute welded normals and transport the old strand tangents through
    # the per-triangle deformation. UV seam duplicates share the same frame.
    _,ids,inv=np.unique(v.round(6),axis=0,return_index=True,return_inverse=True)
    inv=inv.ravel(); f=inv[h['F']]; oldmesh=trimesh.Trimesh(v[ids],f,process=False)
    mesh=trimesh.Trimesh(new[ids],f,process=False)
    n=mesh.vertex_normals.copy(); unchanged=np.linalg.norm(new-v,axis=1)<1.e-9
    o=v[ids][f]; b=new[ids][f]
    def frame(tri,normal): return np.stack((tri[:,1]-tri[:,0],tri[:,2]-tri[:,0],normal),axis=2)
    jac=frame(b,mesh.face_normals) @ np.linalg.pinv(frame(o,oldmesh.face_normals),rcond=1.e-8)
    flow=np.zeros_like(n)
    for j in range(3):
        q=f[:,j]; d=np.einsum('nij,nj->ni',jac,h['flow'][ids][q])
        np.add.at(flow,q,d*oldmesh.area_faces[:,None])
    flow-=n*(flow*n).sum(1)[:,None]
    flow/=np.maximum(np.linalg.norm(flow,axis=1,keepdims=True),1.e-12)
    h['V']=new; h['N']=np.where(unchanged[:,None],h['N'],n[inv])
    h['flow']=np.where(unchanged[:,None],h['flow'],flow[inv])
    np.savez(a.output,**h)
