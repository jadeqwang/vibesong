"""Check whether the terminal points are visible behind the knot from the back."""
import json
import numpy as np
import trimesh
from lib3d import cams
h=np.load('out/hair_j.npz')
m=trimesh.Trimesh(h['V'],h['F'],process=False)
p=json.load(open('out/pens_j.json'));cam=cams.cam('head_back')
out={}
for col in ['pink','blue']:
    d=np.array(p[col]['dir']);tip=np.array(p[col]['tip']);cap=np.array(p[col]['cap'])
    hits,_,_=m.ray.intersects_location([cap],[d])
    exitpoint=hits[np.argmax((hits-cap)@d)]
    uv=cam.project(np.stack([exitpoint,tip,p[col]['cross_xyz']]))[0]
    blocked=bool(m.ray.intersects_any(tip[None,:],cam.z[None,:])[0])
    out[col]=dict(tip_y=float(uv[1,1]),exit_y=float(uv[0,1]),cross_y=float(uv[2,1]),hair_blocks_tip_from_back=blocked)
print(out)
open('out/tips_j.json','w').write(json.dumps(out,indent=2))
