"""Retain the source skinned culling extents across a head LOD edit.

Godot fits directional shadow depth to caster bounds. Preserve the actual
source extrema as indexed, zero-area triangles on the affected surface.
The triangles rasterize no pixels and have no area for collision.
"""
import copy
import numpy as np

def append_accessor(glb,original,arr):
    old=glb.J['accessors'][original]
    data=np.ascontiguousarray(arr).tobytes()
    offset=len(glb.bin)
    pad=(-offset)%4
    glb.bin.extend(b'\0'*pad)
    v=dict(buffer=0,byteOffset=offset+pad,byteLength=len(data))
    source=glb.J['bufferViews'][old['bufferView']]
    if 'target' in source:v['target']=source['target']
    glb.J['bufferViews'].append(v);glb.bin.extend(data)
    a=copy.deepcopy(old);a.update(bufferView=len(glb.J['bufferViews'])-1,count=len(arr))
    a.pop('byteOffset',None)
    if 'min' in a:a['min']=arr.min(0).tolist();a['max']=arr.max(0).tolist()
    glb.J['accessors'].append(a)
    return len(glb.J['accessors'])-1

def preserve(glb,p,old_v):
    attrs=p['attributes']
    j=glb.get(attrs['JOINTS_0']);w=glb.get(attrs['WEIGHTS_0'])
    keep=set()
    for joint in np.unique(j[w>0]):
        group=np.flatnonzero(((j==joint)&(w>0)).any(1))
        keep.update(group[old_v[group].argmin(0)])
        keep.update(group[old_v[group].argmax(0)])
    for target in p.get('targets',[]):
        if 'POSITION' in target:
            pos=old_v+glb.get(target['POSITION'])
            keep.update(pos.argmin(0));keep.update(pos.argmax(0))
    ext=np.array(sorted(keep))
    for descriptor in [attrs]+p.get('targets',[]):
        for k,index in list(descriptor.items()):
            a=glb.get(index)
            v=old_v if descriptor is attrs and k=='POSITION' else a
            descriptor[k]=append_accessor(glb,index,np.concatenate([a,v[ext]]))
    idx=p['indices'];f=glb.get(idx)
    extra=np.repeat(len(old_v)+np.arange(len(ext)),3).astype(f.dtype).reshape(-1,1)
    p['indices']=append_accessor(glb,idx,np.concatenate([f,extra]))
    glb.J['buffers'][0]['byteLength']=len(glb.bin)
