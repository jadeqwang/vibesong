"""Check every active accessor, image and GLB node before publishing both stacks."""
import copy
import hashlib
from badge import HERE,J6,Splice,IMAGE,MESH,j6
from review import write_json
import numpy as np

def active(model):
    # Buffer layout can differ when the same changes were appended in a different order.
    j=copy.deepcopy(model.J)
    for key in ('bufferViews','buffers'):
        j.pop(key)
    for a in j['accessors']:
        a.pop('bufferView',None)
        a.pop('byteOffset',None)
    for im in j['images']:
        im.pop('bufferView',None)
    return j

def compare(before,after,expect_sleeve):
    a,b=[Splice(str(p)) for p in (before,after)]
    ja,jb=active(a),active(b)
    attr=b.prim(MESH)['attributes']
    changed=[]
    for i,_ in enumerate(ja['accessors']):
        def payloads(model):
            acc=model.J['accessors'][i]
            pieces=[acc] if 'bufferView' in acc else []
            if 'sparse' in acc:
                pieces += [acc['sparse'][k] for k in ('indices','values')]
            data=[]
            for piece in pieces:
                view=model.J['bufferViews'][piece['bufferView']]
                start=view.get('byteOffset',0)
                data.append(model.bin[start:start+view['byteLength']])
            return data
        if payloads(a)!=payloads(b):
            changed.append(i)
    permitted=[attr['POSITION'],attr['NORMAL']] if expect_sleeve else []
    assert sorted(changed)==sorted(permitted)
    for i in changed:
        for key in ('min','max'):
            ja['accessors'][i].pop(key,None)
            jb['accessors'][i].pop(key,None)
    assert ja==jb
    textures=[im['name'] for im in ja['images'] if a.image_bytes(im['name'])!=b.image_bytes(im['name'])]
    assert textures==([IMAGE] if expect_sleeve else [])
    return dict(accessors_compared=len(ja['accessors']),changed_accessors=changed,changed_images=textures)

if __name__=='__main__':
    main=HERE/'build/aj7_core_j1c.glb'
    bun=HERE/'build/oj_core_j1c_bun3d_f_aj7.glb'
    baseline=HERE/'tmp/bun_with_j6_stack.glb'
    previous=j6.stack(HERE/'../../../jade_bun/3d_astra_f/build/oj_core_j1c_bun3d_f.glb',['aj60','aj61','aj62'])
    previous.save(str(baseline))
    del previous
    result={
      'j6_to_j7':compare(J6/'build/aj6_core_j1c.glb',main,True),
      'bun_aj6_to_bun_aj7':compare(baseline,bun,True),
      'from_stock_j1c_vs_from_j6':compare(HERE/'tmp/from_pin.glb',main,False),
      'repeat_byte_identical':main.read_bytes()==(HERE/'tmp/repeat.glb').read_bytes(),
      'sha256':{p.name:hashlib.file_digest(p.open('rb'),'sha256').hexdigest() for p in (main,bun)}
    }
    assert result['repeat_byte_identical']
    write_json(HERE/'audit/stack.json',result)
