"""Compare original GLB records and every original non-head buffer byte."""
import hashlib,json,mmap,struct,sys
from pathlib import Path

def load(path):
    file=path.open('rb')
    m=mmap.mmap(file.fileno(),0,access=mmap.ACCESS_READ);file.close()
    n=struct.unpack_from('<I',m,12)[0]
    return json.loads(m[20:20+n]),m,28+n
def audit(src,out):
    j,a,off=load(src);k,b,po=load(out)
    parts={'cap','fringe','CharlieRightCurlEnds'}
    allowed=[];head_access=set()
    for mesh in j['meshes']:
        if mesh['name'] not in parts: continue
        for p in mesh['primitives']:
            for role in ['POSITION','NORMAL']:
                index=p['attributes'][role]
                head_access.add(index)
                v=j['bufferViews'][j['accessors'][index]['bufferView']]
                allowed.append((v.get('byteOffset',0),v.get('byteOffset',0)+v['byteLength']))
    pos=total=0
    for start,end in sorted(allowed)+[(j['buffers'][0]['byteLength'],j['buffers'][0]['byteLength'])]:
        if end<=pos:continue
        assert memoryview(a)[off+pos:off+start]==memoryview(b)[po+pos:po+start]
        total+=start-pos;pos=end
    for field in j:
        if field in ['buffers','meshes','nodes','accessors','scenes']:continue
        if isinstance(j[field],list):assert k[field][:len(j[field])]==j[field],field
        else:assert k[field]==j[field],field
    for idx,rec in enumerate(j['accessors']):
        curr=k['accessors'][idx]
        if idx in head_access:
            curr={x:v for x,v in curr.items() if x not in ('min','max')};rec={x:v for x,v in rec.items() if x not in ('min','max')}
        assert rec==curr
    for i,mesh in enumerate(j['meshes']):
        if mesh['name'] not in parts:assert mesh==k['meshes'][i],mesh['name']
    for field in ['nodes','scenes']:
        for i,rec in enumerate(j[field]):
            curr=dict(k[field][i])
            for key in ['children','nodes']:
                if key in curr and curr[key]!=rec.get(key):
                    assert curr[key][-1]==len(j['nodes']) and k['nodes'][-1]['name']=='CharlieNapeRinglets'
                    curr[key]=curr[key][:-1]
            assert curr==rec
    return dict(source=src.name,combined=out.name,original_bytes_verified_outside_head_ranges=total,
                original_meshes=len(j['meshes']),original_nodes=len(j['nodes']),source_meshes_patched=sorted(parts),
                added_mesh=k['meshes'][-1]['name'],sha256=hashlib.sha256(b).hexdigest())
if __name__=='__main__':
    rows=[audit(Path(a),Path(b)) for a,b in zip(sys.argv[1::2],sys.argv[2::2])]
    Path('delta_verification.json').write_text(json.dumps(rows,indent=1)+'\n');print(rows)
