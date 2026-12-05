"""Write a standard glTF animation so Web viewers and the game can switch both hat morphs together."""
import json
import struct
import sys
from pathlib import Path

src,dst=map(Path,sys.argv[1:3])
data=src.read_bytes()
jsize=struct.unpack_from('<I',data,12)[0]
doc=json.loads(data[20:20+jsize])
blob=bytearray(data[28+jsize:])
def accessor(values):
    while len(blob)%4: blob.append(0)
    start=len(blob)
    blob.extend(struct.pack(f'<{len(values)}f',*values))
    views=doc.setdefault('bufferViews',[])
    views.append(dict(buffer=0,byteOffset=start,byteLength=4*len(values)))
    access=doc.setdefault('accessors',[])
    access.append(dict(bufferView=len(views)-1,componentType=5126,count=len(values),type='SCALAR',min=[min(values)],max=[max(values)]))
    return len(access)-1

time=accessor([0.,1.])
channels=[]; samplers=[]
for i,node in enumerate(doc['nodes']):
    if 'mesh' not in node: continue
    mesh=doc['meshes'][node['mesh']]
    names=mesh.get('extras',{}).get('targetNames',[])
    if 'HatOff' not in names:continue
    off=list(mesh.get('weights',[0.]*len(names)))
    on=off[:]
    off[names.index('HatOff')]=1.
    on[names.index('HatOff')]=0.
    samplers.append(dict(input=time,output=accessor(on+off),interpolation='LINEAR'))
    channels.append(dict(sampler=len(samplers)-1,target=dict(node=i,path='weights')))
assert len(channels)>=2,[n['name'] for n in doc['nodes']]
doc.setdefault('animations',[]).append(dict(name='HatOff',channels=channels,samplers=samplers))
doc['buffers'][0]['byteLength']=len(blob)
j=json.dumps(doc,separators=(',',':')).encode()
j+=b' '*(-len(j)%4)
blob+=b'\0'*(-len(blob)%4)
dst.write_bytes(struct.pack('<4sII',b'glTF',2,28+len(j)+len(blob))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(blob),b'BIN\0')+blob)
print('Wrote',dst,'with',len(channels),'hat channels')
