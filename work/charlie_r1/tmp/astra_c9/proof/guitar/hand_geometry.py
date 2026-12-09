"""Hash visible left-hand mesh state and hand-chain bind transforms, excluding unused primitive vertices."""
from pathlib import Path
import sys, json, hashlib
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[5]/'bakeoff/common/tools'))
from fretlib import Glb

def signature(path):
    g=Glb(path)
    d=g.j
    mesh=next(m for m in d['meshes'] if m['name']=='CharlieBody')
    p=next(p for p in mesh['primitives'] if d['materials'][p['material']]['name']=='JadeSkinPaint_XccArm')
    joints=d['skins'][0]['joints']
    fingers=[k for k,n in enumerate(joints) if d['nodes'][n]['name'].startswith('LeftHand')]
    a=p['attributes']; J=g.acc(a['JOINTS_0']); W=g.acc(a['WEIGHTS_0'])
    faces=g.acc(p['indices']).reshape(-1,3)
    hand=(W*np.isin(J,fingers)).sum(1) >=.97
    ids=np.unique(faces[np.any(hand[faces],axis=1)])
    sha=hashlib.sha256()
    for attr in ('POSITION','NORMAL','JOINTS_0','WEIGHTS_0'):
        sha.update(g.acc(a[attr])[ids].tobytes())
    sha.update(faces[np.any(hand[faces],axis=1)].tobytes())
    sha.update(g.acc(d['skins'][0]['inverseBindMatrices'])[fingers].tobytes())
    for j in fingers:
        n=d['nodes'][joints[j]]
        sha.update(json.dumps({k:n.get(k) for k in ['name','translation','rotation','scale','matrix']},sort_keys=True).encode())
    return {"mesh_vertex_records":len(ids),"joints":len(fingers),"digest":sha.hexdigest()}

if __name__=='__main__':
    a,b=map(Path,sys.argv[1:3])
    result={"oc7":signature(a),"candidate":signature(b)}
    result["identical"]=result["oc7"]==result["candidate"]
    print(json.dumps(result,indent=2))
