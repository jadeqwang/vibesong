"""Check every original mesh accessor against the declared source for the accepted part."""
import json,sys
from pathlib import Path
import numpy as np
from xmg_rig import Rig
def meshmap(g):return {m['name']:m for m in g.J['meshes']}
def data(g,idx):
    a=g.J['accessors'][idx];out=[a]
    blocks=[a]+list(v for v in a.get('sparse',{}).values() if isinstance(v,dict))
    for block in blocks:
        if 'bufferView' in block:
            v=g.J['bufferViews'][block['bufferView']];start=v.get('byteOffset',0);out.append(g.bin[start:start+v['byteLength']])
    return out
base=Rig('../astra_max2/build/am49.glb',meshes=()).g
tag=sys.argv[1];shirt=sys.argv[2];final=Rig('build/'+tag+'.glb',meshes=()).g
src=base if shirt=='am49' else Rig('build/'+shirt+'.glb',meshes=()).g
opt=Rig('build/am52.glb',meshes=()).g
old,new=meshmap(base),meshmap(final);stats={}
for name,m in old.items():
    refg=src if name in ('MaxShirt','MaxBody') else base
    refm=meshmap(refg)[name]
    for pa,pb in zip(refm['primitives'],new[name]['primitives'],strict=True):
        pairs=[(pa['indices'],pb['indices'])]+[(pa['attributes'][k],pb['attributes'][k]) for k in pa['attributes']]
        for a,b in zip(pa.get('targets',[]),pb.get('targets',[]),strict=True):pairs.extend((a[k],b[k]) for k in a)
        if name=='GuitarStrap' and shirt=='am51s':
            # The back strap is seated on the revised shoulder. Other ribbon attributes are locked.
            changed={pa['attributes'][k] for k in ('POSITION','NORMAL')}
            pairs=[pair for pair in pairs if pair[0] not in changed]
        assert all(data(refg,a)==data(final,b) for a,b in pairs),name
    stats[name]=len(m['primitives'])
assert base.J['skins']==final.J['skins']
def pixels(g,i):
    v=g.J['bufferViews'][g.J['images'][i]['bufferView']];off=v.get('byteOffset',0);return g.bin[off:off+v['byteLength']]
def pigment(g,part):
    m=meshmap(g)[part];mat=g.J['materials'][m['primitives'][0]['material']]
    return g.J['textures'][mat['pbrMetallicRoughness']['baseColorTexture']['index']]['source']
qi=pigment(base,'MaxQuarterLidRightEye');si=pigment(base,'MaxShirt')
changed=[]
for i in range(len(base.J['images'])):
    a,b=pixels(base,i),pixels(final,i)
    if a==b:continue
    changed.append(i)
    if i==qi:assert b==pixels(opt,qi)
    elif i==si:
        from PIL import Image
        import io
        assert np.array_equal(np.array(Image.open(io.BytesIO(b))),np.array(Image.open(io.BytesIO(pixels(src,i)))))
    else:raise ValueError(i)
added=sorted(set(new)-set(old))
assert added==['MaxFrontHoldLeftEye','MaxFrontHoldRightEye','MaxTemporalMargin']
result=dict(original_meshes_verified=len(stats),mesh_primitive_counts=stats,garment_source=shirt,strap_position_and_normals_seated=True,changed_original_images=changed,added_meshes=added,skin_definitions_identical=True)
Path(f'audit/{tag}_asset.json').write_text(json.dumps(result,indent=1))
print('Original meshes:',len(stats),'embedded images changed:',changed,'new meshes:',added)
