"""Evaluate the published glTF animation independently of the shot JSON."""
import copy,json,sys,numpy as np
from pathlib import Path
from xmg_rig import Rig
import xmc_skel as xs
tag=sys.argv[1];stand=sys.argv[2];r=Rig(f'build/{tag}.glb');g=r.g;j=copy.deepcopy(g.J);d=json.load(open(f'build/{tag}_pose.json'))
clip=next(a for a in j['animations'] if a['name']=='Max Guitar Hold');correctives={}
for ch in clip['channels']:
 node=j['nodes'][ch['target']['node']];track=ch['target']['path'];sam=clip['samplers'][ch['sampler']];v=g.get(sam['output'])
 assert np.isfinite(v).all() and np.allclose(v[0],v[-1])
 if track=='rotation':
  assert abs(np.linalg.norm(v[0])-1)<1e-5;node['rotation']=v[0].tolist()
 else:
  assert track=='weights' and np.all(v==1.);mesh=j['meshes'][node['mesh']];assert mesh['weights']==[0.] and mesh['extras']['targetNames']==['FretGaze'];correctives[node['name']]=1
poses=dict(d['pose']);poses.update({b:[*d['gaze'],0] for b in ['LeftEye','RightEye']})
q,x=r.fk(poses);G=xs.node_globals(j);errors={n:float(np.linalg.norm(x[n]-G[i][:3,3])*1000) for n,i in zip(r.names,j['skins'][0]['joints'])}
guitar=Rig(f'build/{tag}.glb',meshes=['MaxShirt','MaxBody']);plain=Rig(f'build/{stand}.glb',meshes=['MaxShirt','MaxBody'])
delta={}
for k in plain.M:
 a=plain.M[k]['P'];b=guitar.M[k]['P'];x0,y,z=a.T
 sel=(abs(x0)<.27)&(y>1.13)&(y<1.35)
 delta[k]={'vertices':int(sel.sum()),'max_shoulder_displacement_between_rests_mm':float(np.linalg.norm((a-b)[sel],axis=1).max()*1000)}
 assert delta[k]['max_shoulder_displacement_between_rests_mm']<1e-4
assert max(errors.values())<.001 and len(correctives)>=4
print(clip['name'],len(clip['channels']),max(errors.values()),delta)
Path(f'audit/{tag}_clip.json').write_text(json.dumps(dict(clip=clip['name'],channels=len(clip['channels']),max_joint_error_mm=max(errors.values()),active_optical_shapes=correctives,shoulders=delta),indent=1))
