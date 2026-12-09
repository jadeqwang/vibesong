"""Recover the exported hold from its tracks and verify the legs, optical keys and unchanged upper rig."""
import copy,json,sys
import numpy as np
from pathlib import Path
from xmg_rig import Rig
import xmc_skel as xs
def payload(g,s):return g.get(s['output'])
tag=sys.argv[1];src=Rig('../astra_max3/build/am59.glb',meshes=()).g
r=Rig('build/'+tag+'.glb',meshes=());g=r.g;pose=json.loads(Path('build/'+tag+'_pose.json').read_text())
def tracks(g):
    clip=next(a for a in g.J['animations'] if a['name']=='Max Guitar Hold')
    return {(g.J['nodes'][ch['target']['node']]['name'],ch['target']['path']):(ch['target']['node'],clip['samplers'][ch['sampler']]) for ch in clip['channels']}
orig=tracks(src);new=tracks(g);j=copy.deepcopy(g.J);changed=[];added=[];active={}
for (n,path),(idx,s) in new.items():
    q=payload(g,s)
    if path=='rotation':
        assert np.allclose(q[0],q[1]) and abs(np.linalg.norm(q[0])-1)<1e-6
        j['nodes'][idx]['rotation']=q[0].tolist()
    if (n,path) in orig:
        q0=payload(src,orig[n,path][1])
        if not np.array_equal(q,q0):changed.append(n)
    else:
        assert path=='weights'
        mesh=g.J['meshes'][g.J['nodes'][idx]['mesh']]
        assert mesh['weights']==[0.] and mesh['extras']['targetNames']==['FretGaze'] and np.array_equal(q.ravel(),[1.,1.])
        added.append(n)
assert set(orig)==set(new)
allowed={s+n for s in ['Left','Right'] for n in ['ArmFret','ForeArm','Hand']}
allowed.update('LeftHand'+f+str(i) for f in ('Index','Middle','Ring') for i in (1,2))
assert set(changed)<=allowed,changed
expected=dict(pose['pose']);expected.update({b:[*pose['gaze'],0] for b in ['LeftEye','RightEye']})
_,p=r.fk(expected);G=xs.node_globals(j)
error=max(np.linalg.norm(p[n]-G[i][:3,3])*1000 for n,i in zip(r.names,j['skins'][0]['joints']))
assert error<.01
basepose=json.loads(Path('../astra_max3/build/am59_pose.json').read_text())['pose']
q0,x0=r.fk(basepose);q1,x1=r.fk(pose['pose'])
result=dict(changed_original_tracks=changed,added_hold_only_tracks=added,max_fk_error_mm=error,ankles={s:dict(displacement_mm=((x1[s]-x0[s])*1000).round(3).tolist(),rotation_deg=float(np.rad2deg((q1[s]*q0[s].inv()).magnitude()))) for s in ['LeftFoot','RightFoot']})
Path(f'audit/{tag}_clip.json').write_text(json.dumps(result,indent=1))
print(result)
