"""Find a supported elbow swivel with the grip frame fixed, using signed ray gaps."""
import numpy as np
import trimesh
from scipy.spatial.transform import Rotation
from xmg_rig import q2eul
import xmg_guitar as guitar
import xmg_place as place

def clear(rig,p,placement,faces,dominant):
    body=next(piece for piece in guitar.parts() if piece['name']=='GuitarBody')
    bout=trimesh.Trimesh(body['V'],body['F'],process=False)
    q,x=rig.fk(p)
    a,e,h=['Right'+n for n in ('ArmFret','ForeArm','Hand')]
    axis=x[h]-x[a];axis/=np.linalg.norm(axis)
    forefaces=faces[np.isin(dominant,['RightForeArm','RightHand'])[faces].all(1)]
    for angle in [0]+[sign*n for n in range(1,26) for sign in (1,-1)]:
        swivel=Rotation.from_rotvec(axis*np.deg2rad(angle))
        qa=swivel*q[a]; qe=swivel*q[e]
        p[a]=q2eul(q[rig.parent[a]].inv()*qa)
        p[e]=q2eul(qa.inv()*qe)
        p[h]=q2eul(qe.inv()*q[h])
        verts=(rig.skin('MaxBody',p)-placement['C'])@place.R_of(placement)/placement['scale']
        tri=trimesh.Trimesh(verts,forefaces,process=False)
        samples,_=trimesh.sample.sample_surface(tri,3500,seed=14)
        samples=np.r_[samples,verts[np.unique(forefaces)]]
        gaps=[]
        for group in np.array_split(samples,8):
            starts=group.copy(); starts[:,2]=.19
            hit,idx,_=bout.ray.intersects_location(starts,np.tile([0.,0.,-1.],(len(group),1)),multiple_hits=False)
            gaps.extend((group[idx,2]-hit[:,2])*placement['scale']*1000)
        if min(gaps)>.8:
            print('elbow swivel deg',angle,'sampled clearance mm',min(gaps))
            return
    raise ValueError('No clear forearm position')
