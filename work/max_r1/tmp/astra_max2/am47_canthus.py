"""Pull the three protruding far-canthus surfaces inside the actual posed head silhouette."""
import sys
import numpy as np
from PIL import Image
from am43_fit import project
from am43_fit import Layers
from am49_optics import attach
from xmg_rig import Rig

def trim(src,dst):
    model=Rig(src,meshes=());g=model.g
    layers=Layers('build/am32.glb','build/am32_pose.json')
    clip=next(a for a in g.J['animations'] if a['name']=='Max Guitar Hold')
    im=np.asarray(Image.open('audit/am40/probe/eye_-16_0_body.png').convert('RGB'))
    fg=(np.abs(im.astype(int)-im[-1,-1]).max(2)>9)
    boundary=np.max(np.where(fg,np.arange(im.shape[1]),0),axis=1)
    right=np.array([np.cos(np.deg2rad(-16)),0.,-np.sin(np.deg2rad(-16))])
    names=('Upper1','Lower1','MaxFretLidLeftEye')
    rig=Rig(src,meshes=names);mats=rig.mats(layers.pose)
    for node,n in enumerate(g.J['nodes']):
        if n.get('name') not in names:continue
        name=n['name'];m=rig.M[name];mesh=g.J['meshes'][n['mesh']];pr=mesh['primitives'][0]
        xy=project(layers,layers.tm[name].vertices,-16)
        limit=np.interp(xy[:,1],np.arange(len(boundary)),boundary)-4.
        # The soft hinge is essentially zero on internal points. In the far
        # temporal corner it keeps the painted margin several pixels inside skin.
        excess=1.25*np.logaddexp(0.,(xy[:,0]-limit)/1.25)
        world=-np.outer(excess*.115/360,right)
        A=(mats[m['J']]*m['W'][:,:,None,None]).sum(1)
        ds=np.linalg.solve(A[:,:3,:3],world[:,:,None])[:,:,0]
        if name.startswith('MaxFretLid'):
            index=pr['targets'][0]['POSITION'];val=g.get(index)+ds;g.put(index,val)
            g.J['accessors'][index].update(min=val.min(0).tolist(),max=val.max(0).tolist())
        else:attach(g,mesh,node,clip,[ds])
    g.save(dst)
if __name__=='__main__':trim(*sys.argv[1:])
