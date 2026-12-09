"""Inspect the separate legacy cap-stow morph in addition to seated-cap ROM."""
import json,sys
import numpy as np
from rom import ROOT,GLB,bvh,fcl
def run(tag):
    g=GLB(ROOT/'build'/f'{tag}.glb')
    result={}
    for w in [0,.25,.5,.75,1]:
        meshes=[]
        for name in ['cap','fringe','CharlieRightCurlEnds','CharlieNapeRinglets']:
            for m in [m for m in g.J['meshes'] if m['name']==name]:
                targets=m.get('extras',{}).get('targetNames',[])
                for p in m['primitives']:
                    v=g.get(p['attributes']['POSITION'])
                    if 'HatOff' in targets:v=v+w*g.get(p['targets'][targets.index('HatOff')]['POSITION'])
                    f=g.get(p['indices']).reshape(-1,3)
                    meshes.append(bvh(v,f))
        total=0
        for h in meshes[1:]:
            total+=fcl.collide(meshes[0],h,fcl.CollisionRequest(num_max_contacts=200000,enable_contact=True),fcl.CollisionResult())
        result[str(w)]=total
    return result
if __name__=='__main__':
    result={t:run(t) for t in sys.argv[1:]}
    (ROOT/'cap_stow.json').write_text(json.dumps(result,indent=1)+'\n')
    print(result)
