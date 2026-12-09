"""Bun h: replace the two accessory primitives directly on each corresponding released f GLB."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path('../../jade_r15/tmp/opus_j5').resolve()))
from splice import Splice
hair_path = sys.argv[1] if len(sys.argv)>1 else 'out/hair_h.npz'
dest = Path(sys.argv[2]) if len(sys.argv)>2 else Path('build')
dest.mkdir(parents=True,exist_ok=True)
h = np.load(hair_path)
pencils = np.load('out/pencils.npz')
for suffix in ['', '_aj6']:
    name='oj_core_j1c_bun3d_'
    s=Splice(str(Path('../3d_astra_f/build')/(name+'f'+suffix+'.glb')))
    flow=h['flow']
    col=np.column_stack((1+flow[:,0],1-flow[:,2],1+flow[:,1],np.full(len(flow),2)))/2
    joint=s.attr('JadeBunHair','JOINTS_0')[0]
    weights=s.attr('JadeBunHair','WEIGHTS_0')[0]
    s.replace_prim('JadeBunHair',POSITION=h['V'],NORMAL=h['N'],indices=h['F'],
                   TEXCOORD_0=h['UV'],TEXCOORD_1=np.c_[h['UV'][:,0],np.ones(len(flow))],
                   COLOR_0=np.rint(np.clip(col,0,1)*65535),JOINTS_0=np.tile(joint,(len(flow),1)),
                   WEIGHTS_0=np.tile(weights,(len(flow),1)))
    for i,prim in enumerate(s.mesh('JadePencils')['primitives']):
        material=s.J['materials'][prim['material']]['name']
        key=material.replace('_','/',1)
        for field,attr in [('POSITION','V'),('NORMAL','N')]:
            s.put_attr('JadePencils',field,pencils[key+'/'+attr].astype('float32'),i)
    s.save(str(dest/(name+'h'+suffix+'.glb')))
