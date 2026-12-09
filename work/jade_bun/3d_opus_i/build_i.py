"""Bun i: replace the hair + pencil primitives on f's released bare GLB (jacket tags are re-applied afterwards with
astra_j7/combine.sh). usage: build_i.py HAIR.npz PENCILS.npz OUT.glb"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path('../../jade_r15/tmp/opus_j5').resolve()))
from splice import Splice
hair_path, pen_path, out = sys.argv[1:4]
h = np.load(hair_path); pencils = np.load(pen_path)
s=Splice('../3d_astra_f/build/oj_core_j1c_bun3d_f.glb')
flow=h['flow']
col=np.column_stack((1+flow[:,0],1-flow[:,2],1+flow[:,1],np.full(len(flow),2)))/2
joint=s.attr('JadeBunHair','JOINTS_0')[0]; weights=s.attr('JadeBunHair','WEIGHTS_0')[0]
s.replace_prim('JadeBunHair',POSITION=h['V'],NORMAL=h['N'],indices=h['F'],
               TEXCOORD_0=h['UV'],TEXCOORD_1=np.c_[h['UV'][:,0],np.ones(len(flow))],
               COLOR_0=np.rint(np.clip(col,0,1)*65535),JOINTS_0=np.tile(joint,(len(flow),1)),
               WEIGHTS_0=np.tile(weights,(len(flow),1)))
for i,prim in enumerate(s.mesh('JadePencils')['primitives']):
    key=s.J['materials'][prim['material']]['name'].replace('_','/',1)
    for field,attr in [('POSITION','V'),('NORMAL','N')]:
        s.put_attr('JadePencils',field,pencils[key+'/'+attr].astype('float32'),i)
s.save(out)
