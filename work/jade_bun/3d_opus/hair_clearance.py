"""Signed, nearest-head triangle distance on unique used hair vertices."""
import json,sys
from pathlib import Path
import numpy as np,trimesh
from lib3d import GLB,CORE,load_mesh
v,f=load_mesh(GLB(CORE),'Body')
head=trimesh.Trimesh(v,f[v[f][:,:,1].min(1)>1.25],process=False)
out={}
for path in sys.argv[1:]:
    h=np.load(path)
    indices=np.unique(h['F']); points=np.unique(h['V'][indices].round(7),axis=0)
    signed=[]
    for start in range(0,len(points),256):
        p=points[start:start+256]
        surface,distance,tri=trimesh.proximity.closest_point(head,p)
        signed.extend(1000*distance*np.sign(((p-surface)*head.face_normals[tri]).sum(1)))
    sd=np.array(signed)
    out[path]=dict(vertices=len(sd),inside=int((sd<0).sum()),deeper_than_2mm=int((sd < -2).sum()),min_mm=float(sd.min()),p01_mm=float(np.percentile(sd,1)))
Path('out/hair_clearance.json').write_text(json.dumps(out,indent=1))
print(out)
