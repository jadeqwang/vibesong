"""Compare visible-mesh accessors and all material/image definitions to the starting release."""
import json
from pathlib import Path
from lib3d import GLB

def image_bytes(g,im):
    bv=g.J['bufferViews'][im['bufferView']]
    start=bv.get('byteOffset',0)
    return bytes(g.bin[start:start+bv['byteLength']])

results={}
for suffix in ('','_aj7'):
    old=GLB('../3d_opus_i/build/oj_core_j1c_bun3d_i'+suffix+'.glb')
    new=GLB('build/oj_core_j1c_bun3d_j'+suffix+'.glb')
    names=[m['name'] for m in old.J['meshes']]
    assert names==[m['name'] for m in new.J['meshes']]
    assert old.J['nodes']==new.J['nodes']
    assert old.J['skins']==new.J['skins']
    assert old.J['materials']==new.J['materials']
    assert len(old.J['images'])==len(new.J['images'])
    for a,b in zip(old.J['images'],new.J['images']):
        assert image_bytes(old,a)==image_bytes(new,b)
    count=0
    for m1,m2 in zip(old.J['meshes'],new.J['meshes']):
        if m1['name'] in ('JadeBunHair','JadePencils'):continue
        assert m1==m2
        for prim in m1['primitives']:
            ids=list(prim['attributes'].values())+[prim['indices']]
            for target in prim.get('targets',[]):ids.extend(target.values())
            for ai in ids:
                a=old.J['accessors'][ai]
                assert a==new.J['accessors'][ai]
                blocks=[a] if 'bufferView' in a else []
                if 'sparse' in a:blocks.extend([a['sparse']['indices'],a['sparse']['values']])
                for block in blocks:
                    assert image_bytes(old,block)==image_bytes(new,block)
                count+=1
    results['j'+suffix]=dict(unedited_meshes=len(names)-2,mesh_accessors_verified=count,
        image_count=len(old.J['images']),material_count=len(old.J['materials']))
Path('out/structure.json').write_text(json.dumps(results,indent=2))
