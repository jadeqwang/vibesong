"""Seat the insert ahead of the complete playing eye stack, including the legacy cards."""
import numpy as np,trimesh
from am_surface import Surface
from xmg_rig import Rig

class Layers(Surface):
    def __init__(self,src,pose):
        super().__init__(src,pose)
        names=('MaxFret','Upper','Lower')
        mesh_names=[m['name'] for m in self.r.g.J['meshes'] if m['name'].startswith(names)]
        rig=Rig(src,meshes=mesh_names);mats=rig.mats(self.pose)
        for name in mesh_names:
            mesh=rig.M[name]; gm=next(m for m in rig.g.J['meshes'] if m['name']==name)
            pr=gm['primitives'][0];P=mesh['P'].copy()
            if 'FretGaze' in gm.get('extras',{}).get('targetNames',[]):
                target=pr['targets'][gm['extras']['targetNames'].index('FretGaze')];P+=rig.g.get(target['POSITION'])
            A=(mats[mesh['J']]*mesh['W'][:,:,None,None]).sum(1)
            V=np.einsum('nij,nj->ni',A[:,:3,:3],P)+A[:,:3,3]
            self.tm[name]=trimesh.Trimesh(V,mesh['F'],process=False)

    def layer_depth(self,xy):
        origins,directions=self.rays(xy)
        depth=np.full(len(xy),np.inf)
        for tm in self.tm.values():
            hit,idx,_=tm.ray.intersects_location(origins,directions,multiple_hits=False)
            if len(idx):depth[idx]=np.minimum(depth[idx],np.linalg.norm(hit-origins[idx],axis=1))
        return depth

def project(surface,points,angle):
    yaw=np.deg2rad(angle)
    right=[np.cos(yaw),0.,-np.sin(yaw)]
    relative=points-surface.C
    return np.c_[320+relative@right*360/.115,180-relative[:,1]*360/.115]
