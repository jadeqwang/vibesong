"""Certify the only changed geometry, including all materials and animation tracks."""
import json,sys
from pathlib import Path
import numpy as np
from ab_build import GLB,primitive

def prove(before,tag):
    g,h=GLB(before),GLB(f'build/{tag}.glb')
    a=primitive(g,'MaxShirt')['attributes']
    uv=g.get(a['TEXCOORD_0'])
    leaf=(uv[:,0]>1682/2048)&(uv[:,0]<1967/2048)&(uv[:,1]>.03134)&(uv[:,1]<136/2048)
    allowed={a['POSITION'],a['NORMAL']}
    changed={}
    for k in ('animations','nodes','skins','images','textures','materials','meshes','bufferViews'):
        assert g.J.get(k)==h.J.get(k),k
    for n in ['POSITION','NORMAL']:
        old,new=g.get(a[n]),h.get(a[n]);delta=np.any(new!=old,axis=1)
        assert not np.any(delta&~leaf)
        changed[n]=int(delta.sum())
    permitted={g.J['accessors'][i]['bufferView'] for i in allowed}
    for i,v in enumerate(g.J['bufferViews']):
        if i not in permitted:
            l=v['byteLength'];start=v.get('byteOffset',0)
            assert g.bin[start:start+l]==h.bin[start:start+l],i
    Path(f'audit/{tag}_leaf_payload.json').write_text(json.dumps(dict(changed=changed,other_buffers_identical=True),indent=1))
prove(*sys.argv[1:])
