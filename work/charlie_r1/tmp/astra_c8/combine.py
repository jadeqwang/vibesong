"""Apply c8 head to an oc5u-compatible body. Usage: python combine.py BODY.glb OUTPUT.glb"""
import argparse
import hashlib
import os
import sys
import tempfile
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path[:0]=[str(ROOT.parent/'opus_c3'),str(ROOT.parent/'astra_c4')]
from male.xcc_glb import GLB
from glbappend import append
from scripts.caster_bounds import preserve

def combine(src,out,delta):
    if src.resolve()==out.resolve():
        raise ValueError('Use a distinct output path')
    b=GLB(src)
    names=[b.J['nodes'][j]['name'] for j in b.J['skins'][0]['joints']]
    with np.load(delta,allow_pickle=False) as d:
        if names!=d['joint_names'].tolist():
            raise ValueError('Head rig joint order differs')
        meshes={m['name']:m for m in b.J['meshes']}
        if 'CharlieNapeRinglets' in meshes:
            raise ValueError('Body already contains a rear lock mesh')
        sources={}
        for key in d.files:
            if not key.endswith('.source'): continue
            name,i,k=key.split('.')[:3]
            p=meshes[name]['primitives'][int(i)]
            ai=p['attributes'][k]
            for arr,ref in [(b.get(ai),d[key]),(b.get(p['indices']),d[f'{name}.{i}.topology'])]:
                if hashlib.sha256(arr.tobytes()).hexdigest()!=str(ref):
                    raise ValueError(f'Incompatible existing head at {key}')
            if k=='POSITION':sources[name,int(i)]=b.get(ai)
            b.put(ai,d[key.removesuffix('.source')])
        for (name,i),v in sources.items():
            preserve(b,meshes[name]['primitives'][i],v)
        mesh={k:d[k] for k in ['V','F','N','J','W','UV']}
        mesh.update(name='CharlieNapeRinglets',material=dict(name='JadeEyePaint_CharlieNape',tex=0,doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.92)))
        with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
            intermediate=Path(tmp)/'patched.glb'
            b.save(intermediate)
            del b
            target=Path(tmp)/'combined.glb'
            append(intermediate,target,[mesh],[('NapeHair',d['png'].tobytes())])
            os.replace(target,out)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('body',type=Path);ap.add_argument('output',type=Path)
    ap.add_argument('--delta',type=Path,default=ROOT/'build/ac8_head_delta.npz')
    args=ap.parse_args();combine(args.body,args.output,args.delta)
