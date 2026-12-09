"""Check the deformation of every used lower-torso body vertex in dressed and ROM assets."""
import sys
import numpy as np
from male.xcc_glb import GLB

def edits(src,dst):
    b,n=GLB(src),GLB(dst)
    m=next(m for m in b.J['meshes'] if m['name']=='CharlieBody')
    all_points=[]
    for p in m['primitives']:
        f=np.unique(b.get(p['indices']))
        a=p['attributes']['POSITION']
        old,new=b.get(a)[f],n.get(a)[f]
        mask=np.any(new!=old,axis=1)
        all_points.extend(map(tuple,np.hstack([old[mask],new[mask]])))
    return set(all_points)
dressed,bare=[edits(a,b) for a,b in zip(['build/oc02.glb','build/oc02_bare.glb'],sys.argv[1:])]
print('unique moved source positions and destinations',len(dressed),len(bare),'disagreement',len(dressed^bare))
assert dressed==bare and len(bare)>0
