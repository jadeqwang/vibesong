"""Check tag isolation, stacking, repeatability and GLB contents on both hair assemblies."""
import hashlib, json
from panels import *
from splice import Splice, decode
from j6 import stack, SOURCE, IMAGE


def digest(data):
    return hashlib.sha256(data).hexdigest()

def audit(before,after):
    a,b=Splice(str(before)),Splice(str(after))
    def payload(g,view):
        off=view.get('byteOffset',0)
        return bytes(g.bin[off:off+view['byteLength']])
    def changed_array(k):
        aa=a.J[k];bb=b.J[k]
        if len(aa)!=len(bb):raise ValueError(f'{k} count changed')
        return [i for i,(x,y) in enumerate(zip(aa,bb)) if x!=y]
    fields=[k for k in a.J if a.J[k]!=b.J.get(k)]
    imgs=changed_array('images');nodes=changed_array('nodes')
    views=[i for i,v in enumerate(a.J['bufferViews']) if payload(a,v)!=payload(b,b.J['bufferViews'][i])]
    attrs=[]
    for mesh in a.J['meshes']:
        for i,prim in enumerate(mesh['primitives']):
            for k,idx in prim['attributes'].items():
                ac=a.J['accessors'][idx]
                if ac.get('bufferView') in views:
                    attrs.append([mesh['name'],i,k])
    protected=all(n not in ('Body','Eyes','JadeHair','Lash','TeethLib','TongueLib','JadeNeckTop') for n,i,k in attrs)
    assert protected and 'meshes' not in fields
    return dict(fields=fields,nodes=[a.J['nodes'][i]['name'] for i in nodes],images=[a.J['images'][i]['name'] for i in imgs],changed_buffer_views=views,attrs=attrs)
def same_changed_parts(a,b):
    for mesh in ['JadeBody','JadeJacket2','JadePants2','JadeCargoWebbing','JadeShoeSole','JadeShoes2']:
        for attr in ('POSITION','NORMAL'):
            assert np.array_equal(a.attr(mesh,attr),b.attr(mesh,attr)),(mesh,attr)
    assert a.J['nodes']==b.J['nodes']
    assert a.image_bytes(IMAGE)==b.image_bytes(IMAGE)
    assert np.array_equal(a.get(a.J['skins'][0]['inverseBindMatrices']),b.get(b.J['skins'][0]['inverseBindMatrices']))
if __name__=='__main__':
    tags=['aj60','aj61','aj62'];final='build/aj6_core_j1c.glb'
    result={tag:audit(SOURCE, 'build/'+tag+'.glb') for tag in tags}
    result['stack']=audit(SOURCE,final)
    store=Splice(final)
    reordered=stack(SOURCE,list(reversed(tags)))
    same_changed_parts(reordered,store)
    repeated=stack(final,tags);assert repeated.J==store.J and repeated.bin==store.bin
    for branch in ['astra','opus']:
        old=HERE/f'../../../jade_bun/3d_{branch}/build/oj_core_j1c_bun3d_b.glb'
        new='build/bun_transfer.glb' if branch=='astra' else 'build/bun_opus_transfer.glb'
        result['bun_'+branch]=audit(old,new)
        assert not result['bun_'+branch]['nodes']
        assert {tuple(row) for row in result['bun_'+branch]['attrs']}=={('JadeJacket2',0,'POSITION'),('JadeJacket2',0,'NORMAL')}
        assert Splice(new).image_bytes(IMAGE)==store.image_bytes(IMAGE)
    for raw,release in [('aj6f','aj60')]:
        u,v=Splice('build/'+raw+'.glb'),Splice('build/'+release+'.glb')
        same_changed_parts(u,v)
    result['source_sha256']=digest(SOURCE.read_bytes())
    result['output_sha256']=digest(Path(final).read_bytes())
    result['swapped_stack_same_body']=True
    result['repeat_identical_bin_and_json']=True
    print(json.dumps(result,indent=1))
