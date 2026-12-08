"""Texture sampling and animation helpers for the two hold-only eye surfaces."""
import io
import numpy as np
from PIL import Image
from am_eyes import acc

def smooth(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)

def pigment(g,primitive):
    pbr=g.J['materials'][primitive['material']]['pbrMetallicRoughness']
    texture=g.J['textures'][pbr['baseColorTexture']['index']]
    view=g.J['bufferViews'][g.J['images'][texture['source']]['bufferView']]
    start=view.get('byteOffset',0)
    return np.asarray(Image.open(io.BytesIO(g.bin[start:start+view['byteLength']])).convert('RGB'))

def sample(image,x,y):
    x=np.clip(x,0,image.shape[1]-1.001);y=np.clip(y,0,image.shape[0]-1.001)
    u=x.astype(int);v=y.astype(int);a=(x-u)[...,None];b=(y-v)[...,None]
    top=(1-a)*image[v,u]+a*image[v,u+1]
    bottom=(1-a)*image[v+1,u]+a*image[v+1,u+1]
    return top*(1-b)+bottom*b

def attach(g,mesh,node,clip,deltas):
    names=mesh.setdefault('extras',{}).setdefault('targetNames',[])
    assert 'FretGaze' not in names
    for pr,ds in zip(mesh['primitives'],deltas,strict=True):
        pr.setdefault('targets',[]).append(dict(POSITION=acc(g,ds,'VEC3')))
    mesh.setdefault('weights',[0.]*len(names)).append(0.);names.append('FretGaze')
    weights=np.zeros((2,len(names)));weights[:,-1]=1
    index=len(clip['samplers'])
    clip['samplers'].append(dict(input=clip['samplers'][0]['input'],output=acc(g,weights.reshape(-1,1),'SCALAR'),interpolation='STEP'))
    clip['channels'].append(dict(sampler=index,target=dict(node=node,path='weights')))
