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

name = 'oj_core_j1c_bun3d_'
result = {}
for suffix in ['', '_aj6']:
    old = Path('../3d_astra_f/build')/(name+'f'+suffix+'.glb')
    new = Path('build')/(name+'h'+suffix+'.glb')
    delta = compare(old,new)
    assert set(delta['meshes']) == {'JadeBunHair','JadePencils'} and not delta['images']
    result['f_to_h'+suffix] = delta
r = compare(Path('tmp/reapplied.glb'),Path('build')/(name+'h_aj6.glb'))
assert r == {'meshes':{},'images':[]}
result['reapplied_aj60_aj61_to_release'] = r
Path('out/mesh_check.json').write_text(json.dumps(result,indent=2))
