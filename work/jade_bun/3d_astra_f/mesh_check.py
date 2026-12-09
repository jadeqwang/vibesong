"""Prove which mesh primitives and images changed at each handoff, including morph targets."""
from pathlib import Path
import json
import hashlib
from lib3d import GLB

def signature(glb,value):
    if not isinstance(value,dict):return value
    out={}
    for key,child in value.items():
        if key=='bufferView':
            view=glb.J['bufferViews'][child]; offset=view.get('byteOffset',0)
            raw=memoryview(glb.bin)[offset:offset+view['byteLength']]
            out[key]=(view.get('byteStride'),hashlib.sha256(raw).hexdigest())
        else: out[key]=signature(glb,child)
    return out

def compare(left,right):
    a,b=GLB(str(left)),GLB(str(right))
    result={}
    for m,n in zip(a.J['meshes'],b.J['meshes'],strict=True):
        name=m['name']; assert name==n['name']
        changed=set()
        for p,q in zip(m['primitives'],n['primitives'],strict=True):
            fields=lambda r:{**r['attributes'],'indices':r['indices'],**{
                f'morph{i}.{k}':v for i,tar in enumerate(r.get('targets',[])) for k,v in tar.items()}}
            x,y=fields(p),fields(q);assert set(x)==set(y)
            for k in x:
                if signature(a,a.J['accessors'][x[k]])!=signature(b,b.J['accessors'][y[k]]):changed.add(k)
        if changed: result[name]=sorted(changed)
    images=[im['name'] for im,jm in zip(a.J['images'],b.J['images'],strict=True) if signature(a,im)!=signature(b,jm)]
    return {'meshes':result,'images':images}

base=Path('build/oj_core_j1c_bun3d_f.glb')
aj=Path('build/oj_core_j1c_bun3d_f_aj6.glb')
e=Path('../3d_opus_e/build')
r={'e_to_f':compare(e/'oj_core_j1c_bun3d_e.glb',base),
   'e_aj6_to_f_aj6':compare(e/'oj_core_j1c_bun3d_e_aj6.glb',aj),
   'f_to_f_aj6':compare(base,aj)}
for k in ['e_to_f','e_aj6_to_f_aj6']:
    assert set(r[k]['meshes'])=={'JadeBunHair','JadePencils'} and not r[k]['images']
assert set(r['f_to_f_aj6']['meshes'])=={'JadeJacket2'}
print(r);Path('out/mesh_check.json').write_text(json.dumps(r,indent=2))
