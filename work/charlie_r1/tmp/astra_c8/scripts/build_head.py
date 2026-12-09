"""Fit the three existing trials together and serialize the head-only replacement attributes."""
import hashlib
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT.parent/'opus_c5/head/scripts')]
from male.xcc_glb import GLB
from deform import ss
from clearance import solve

def primitives(glb, name):
    return next(m['primitives'] for m in glb.J['meshes'] if m['name'] == name)

def digest(a):
    return hashlib.sha256(a.tobytes()).hexdigest()

def tilt(v):
    # Rotate the crown around the rear band. Fade at the forehead and trim
    # the forward projection of the bill to the narrower drawn side outline.
    x,y,z = v.T
    pivot = np.array([0,1.512,-.080])
    rot = Rotation.from_euler('x',-7,degrees=True).as_matrix()
    delta = (v-pivot)@rot.T+pivot-v
    protect = ss(.020,.095,z)*(1-ss(1.544,1.596,y))
    out = v + delta*(1-protect[:,None])
    out[:,2] -= .023*ss(.052,.167,z)
    rear=ss(.047,.092,-z)*(1-ss(1.519,1.553,y))
    out += rear[:,None]*(v-out)
    # Keep the frontal band and bill seated while the sidewall turns in profile.
    front=ss(.030,.115,z)
    out[:,1]+=front*(v[:,1]-out[:,1])
    out[:,2]+=.010*front
    crown=ss(1.59,1.642,y)
    out[:,1]=(1-crown)*out[:,1]+crown*v[:,1]
    out[:,2]=np.maximum(out[:,2],-.11604)
    out[:,1]=np.maximum(out[:,1],1.50203)
    return out

def width(v):
    x,y,z = v.T
    # Roll the side tips in, retaining the irregular contour of each lock.
    out=v.copy()
    out[:,0] -= np.sign(x)*.0084*ss(.071,.122,abs(x))*(1-ss(.004,.068,z))
    return out

def groom(v):
    out=width(v)
    x,y,z=v.T
    # The cap band has finite thickness. Draw the upper ringlets radially
    # underneath it as they approach the rim, including its rear-left corner.
    angle=np.arctan2(x,z)
    rim=np.interp(angle, rim_angles, rim_y,period=2*np.pi)
    tuck=ss(rim-.014,rim+.010,y)*(1-ss(.028,.068,-z))*(1-ss(.035,.080,z))
    out[:,0] *= 1-.115*tuck
    out[:,2] -= .10*z*tuck
    return out

def transform(v,n,func):
    out=func(v)
    J=np.stack([(func(v+d)-func(v-d))/.00002 for d in np.eye(3)*.00001],axis=-1)
    changed=np.any(out!=v,axis=1)
    n=n.copy()
    n[changed]=(np.linalg.pinv(J[changed].transpose(0,2,1)) @ n[changed,:,None])[:,:,0]
    n[changed]/=np.linalg.norm(n[changed],axis=1,keepdims=True)
    return out.astype('f4'),n.astype('f4')

def gather():
    global rim_angles,rim_y
    base=GLB(ROOT/'build/oc5u.glb')
    old=GLB(ROOT.parent/'opus_c5/head/build/oc5c.glb')
    lock=GLB(ROOT.parent/'astra_c6/build/ac62.glb')
    cap=primitives(old,'cap')[0]
    cv=tilt(old.get(cap['attributes']['POSITION']).astype(float))
    az=np.arctan2(cv[:,0],cv[:,2]); rim_angles=np.linspace(-np.pi,np.pi,72,endpoint=False)
    rim_y=np.array([cv[abs(np.angle(np.exp(1j*(az-a))))<.075,1].min() for a in rim_angles])
    data={}
    for name in ('cap','fringe','CharlieRightCurlEnds'):
        for i,p in enumerate(primitives(old,name)):
            a=p['attributes']
            v=old.get(a['POSITION']).astype(float);n=old.get(a['NORMAL']).astype(float)
            fn=tilt if name=='cap' else groom
            dst=transform(v,n,fn)
            if name!='cap':
                bp=primitives(base,name)[i]
                solved=solve(old,dict(primitives=[cap],vertices=cv),next(m for m in old.J['meshes'] if m['name']==name),i,dst[0].astype(float),base.get(bp['attributes']['POSITION']))
                dst=(solved.astype('f4'),dst[1])
            bp=primitives(base,name)[i]
            data[f'{name}.{i}.topology']=np.array(digest(base.get(bp['indices'])))
            for k,val in zip(('POSITION','NORMAL'),dst):
                key=f'{name}.{i}.{k}'
                data[key]=val
                data[key+'.source']=np.array(digest(base.get(bp['attributes'][k])))
            if name=='fringe' and i==0:
                before=base.get(bp['attributes']['POSITION']).astype(float)
                tree=cKDTree(before)
                replacement=dst[0]
    p=primitives(lock,'CharlieNapeRinglets')[0]
    def get(k):return lock.get(p['attributes'][k])
    v=get('POSITION').astype(float)
    # Transport each entire cross section using the substrate displacement,
    # then lower only the central tips toward the nape contour.
    rings=v.reshape(16,25,12,3)
    centers=rings.mean(2)
    dist,idx=tree.query(centers.reshape(-1,3),k=12)
    w=1/np.maximum(dist,.0005)**2
    off=np.sum(w[:,:,None]*(replacement[idx]-before[idx]),axis=1)/w.sum(1)[:,None]
    rings=rings+off.reshape(16,25,1,3)
    rings[:,:,:,1]-=.0025*(1-ss(.025,.065,abs(rings[:,:,:,0])))*(1-ss(1.39,1.425,rings[:,:,:,1]))
    rings[:,:,:,1]=np.maximum(rings[:,:,:,1],1.38663)
    n=np.cross(np.gradient(rings,axis=1),np.roll(rings,-1,axis=2)-np.roll(rings,1,axis=2))
    n*=np.sign((n*(rings-rings.mean(2,keepdims=True))).sum(-1,keepdims=True))
    n/=np.maximum(1e-12,np.linalg.norm(n,axis=3,keepdims=True))
    data.update(V=rings.reshape(-1,3),N=n.reshape(-1,3),F=lock.get(p['indices']).reshape(-1,3),UV=get('TEXCOORD_0'),J=get('JOINTS_0'),W=get('WEIGHTS_0'))
    mat=lock.J['materials'][p['material']]
    tex=mat['pbrMetallicRoughness']['baseColorTexture']['index']
    view=lock.J['bufferViews'][lock.J['images'][lock.J['textures'][tex]['source']]['bufferView']]
    start=view['byteOffset'];data['png']=np.frombuffer(bytes(lock.bin[start:start+view['byteLength']]),np.uint8)
    data['joint_names']=np.array([base.J['nodes'][j]['name'] for j in base.J['skins'][0]['joints']])
    np.savez_compressed(ROOT/'build/ac8_head_delta.npz',**data)

if __name__=='__main__': gather()
