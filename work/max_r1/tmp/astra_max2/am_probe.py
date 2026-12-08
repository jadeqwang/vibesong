import json,numpy as np
from pathlib import Path
from xmg_rig import Rig
ag=Path('../astra_guitar')
shots=json.loads((ag/'audit/ag14_match.json').read_text())
r=Rig(ag/'build/ag14.glb',meshes=())
q,x=r.fk(shots[0]['pose'])
c=(x['LeftEye']+x['RightEye'])/2
print(c,x['LeftHandMiddle2'])
probes=[]
for pitch,yaw in [[36.89,21.62],[0,0],[12.68,-.79],[12,12],[17,12],[20,16],[23,16]]:
 for a in [-16,0,24]:
  probes.append(dict(shots[0],name=f'eye_{pitch:g}_{yaw:g}_{a}',yaw=a,pitch=0,target=c.tolist(),ortho=.115,res=[640,360],gaze=[pitch,yaw]))
Path('audit/am_probe.json').write_text(json.dumps(probes))
