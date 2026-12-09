"""Prepare boot pair checks for the delivered four poses and eight motion samples."""
import json
from pathlib import Path
import sys
import numpy as np
import glbpose

tag=sys.argv[1]
result=Path('rom')/tag/'boot_pairs'
d=glbpose.load(f'build/{tag}.glb',meshes=['boots_work'])
p=d['meshes']['boots_work'][0]
for group,filename in [('turn',f'build/{tag}_body4.json'),('motion',f'build/{tag}_romshots.json')]:
    for sh in json.load(open(filename)):
        folder=result/(group+'_'+sh['name'])
        folder.mkdir(exist_ok=True,parents=True)
        matrices=glbpose.bone_mats(d,sh['pose'])
        m=np.einsum('nk,nkij->nij',p['W'],matrices[p['J']])
        v=np.einsum('nij,nj->ni',m[:,:3,:3],p['V'])+m[:,:3,3]
        for side in [-1,1]:
            f=p['F']
            f=f[(side*p['V'][f,0]>0).all(1)]
            e=np.unique(np.sort(f[:,[0,1,1,2,2,0]].reshape(-1,2),axis=1),axis=0)
            v[f].astype('<f4').tofile(folder/f'f{side}.bin')
            v[e].astype('<f4').tofile(folder/f'e{side}.bin')
