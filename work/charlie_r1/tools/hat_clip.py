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

# Browsers see a clean front presentation. The Godot shader supplies an angular fade for these extra layers.
for material in doc['materials']:
    if material['name'].startswith('JadeLashPaint_Angled'):
        pbr=material['pbrMetallicRoughness']
        pbr['baseColorFactor']=pbr.get('baseColorFactor',[1,1,1,1])[:3]+[0]
        material['alphaMode']='BLEND'
def clip(name, times, hats, blinks):
    timer=accessor(times)
    channels=[];samplers=[]
    for i,node in enumerate(doc['nodes']):
        if 'mesh' not in node: continue
        mesh=doc['meshes'][node['mesh']]
        names=mesh.get('extras',{}).get('targetNames',[])
        if not any(x in names for x in ['HatOff','x_blink']):continue
        values=[]
        for hat,blink in zip(hats,blinks):
            weights=list(mesh.get('weights',[0.]*len(names)))
            if 'HatOff' in names:weights[names.index('HatOff')]=hat
            if 'x_blink' in names:weights[names.index('x_blink')]=blink
            values.extend(weights)
        samplers.append(dict(input=timer,output=accessor(values),interpolation='LINEAR'))
        channels.append(dict(sampler=len(samplers)-1,target=dict(node=i,path='weights')))
    assert len(channels)>=4
    doc.setdefault('animations',[]).append(dict(name=name,channels=channels,samplers=samplers))
clip('HatOff',[0,1],[0,1],[0,0])
for name,hat in [('Blink',0),('BlinkBare',1)]:
    clip(name,[0.,.12,.24,.42,.60],[hat]*5,[0,1,1,0,0])
doc['buffers'][0]['byteLength']=len(blob)
j=json.dumps(doc,separators=(',',':')).encode()
j+=b' '*(-len(j)%4)
blob+=b'\0'*(-len(blob)%4)
dst.write_bytes(struct.pack('<4sII',b'glTF',2,28+len(j)+len(blob))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(blob),b'BIN\0')+blob)
print('Wrote',dst,[a['name'] for a in doc['animations']])
