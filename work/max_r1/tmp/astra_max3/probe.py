"""Isolate the front temporal line by removing one layer per exposure."""
import sys,json
from pathlib import Path
import numpy as np
from xmg_rig import Rig
from am_eyes import acc
g=Rig('../astra_max2/build/am49.glb',meshes=()).g
names=['MaxQuarterLidLeftEye','MaxFretLidLeftEye','MaxFretSclera','MaxFretIrisLeftEye','Upper1','Lower1','Lash','aw2OrbitalSkin','aw4Highl','aw4Socketl','aw6Lidl','aw1Bridgel']
if len(sys.argv)>1:
    names=[m['name'] for m in g.J['meshes'] if m['name'].startswith(('aw','r6','r7','r18','Upper','Lower')) and m['name'] not in names]
for m in g.J['meshes']:
    if m['name'] not in names:continue
    targets=m.setdefault('extras',{}).setdefault('targetNames',[])
    for pr in m['primitives']:
        p=g.get(pr['attributes']['POSITION']).copy()
        if 'FretGaze' in targets:p+=g.get(pr['targets'][targets.index('FretGaze')]['POSITION'])
        pr.setdefault('targets',[]).append(dict(POSITION=acc(g,p.mean(0)-p,'VEC3')))
    m.setdefault('weights',[0.]*len(targets)).append(0.);targets.append('Hide'+m['name'])
g.J.pop('animations',None);g.save('build/probe'+''.join(sys.argv[1:])+'.glb')
s=json.loads(Path('../astra_max2/audit/am49_detail.json').read_text())[-1]
Path('audit/probe'+''.join(sys.argv[1:])+'_line.json').write_text(json.dumps([dict(s,name=name,shapes={'FretGaze':1.,'Hide'+name:1.}) for name in names]))
