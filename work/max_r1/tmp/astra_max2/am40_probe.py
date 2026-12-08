"""Ablate the eye stack one group at a time on the posed am32, at fixed lighting and two cameras."""
import json
from pathlib import Path
import numpy as np
from xmg_rig import Rig
from am_eyes import acc

groups={'Lid':('MaxFretLid',),'Iris':('MaxFretIris',),'Ball':('MaxFretSclera',),'Lash':('Lash',),'Cards':('r6','r7','Upper','Lower','aw1','aw2','aw4','aw6','r18mShelf')}
g=Rig('build/am32.glb',meshes=()).g
for mesh in g.J['meshes']:
    group=next((k for k,v in groups.items() if mesh['name'].startswith(v)),None)
    if group is None:continue
    names=mesh.setdefault('extras',{}).setdefault('targetNames',[])
    mesh.setdefault('weights',[0.]*len(names)).append(0.)
    for pr in mesh['primitives']:
        P=g.get(pr['attributes']['POSITION']);targets=pr.setdefault('targets',[])
        active=P+g.get(targets[names.index('FretGaze')]['POSITION']) if 'FretGaze' in names else P
        targets.append({'POSITION':acc(g,np.mean(active,axis=0)-active,'VEC3')})
    names.append('Hide'+group)
# The diagnostic cameras supply the weights directly.
g.J.pop('animations',None);g.save('audit/am40_probe.glb')
base=json.load(open('audit/am32_eyes.json'))[:2];out=[]
for s in base:
    for label,hidden in [('all',()),('nolids',['Lid']),('noball',['Ball']),('nolash',['Lash']),('nocards',['Cards']),('plain',['Lid','Cards','Lash']),('body',['Lid','Cards','Lash','Ball','Iris']),('onlycards',['Lid','Ball','Iris','Lash'])]:
        out.append(dict(s,name=s['name']+'_'+label,shapes=dict(FretGaze=1.,**{'Hide'+k:1. for k in hidden})))
Path('audit/am40_probe.json').write_text(json.dumps(out))
