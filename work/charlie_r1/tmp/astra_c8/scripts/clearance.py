"""Seat contacting curls under the open band over the camera-driven hair morph envelope."""
from pathlib import Path
import json
import sys
import numpy as np
from scipy.spatial import cKDTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tmp/fcl'))
from rom import bvh,fcl

def solve(glb,cap,fringe,i,v,original):
    cp=cap['primitives'][0]
    cap_bvh=bvh(cap['vertices'],glb.get(cp['indices']).reshape(-1,3))
    p=fringe['primitives'][i]
    f=glb.get(p['indices']).reshape(-1,3)
    offs={k:glb.get(t['POSITION']) for k,t in zip(fringe['extras']['targetNames'],p['targets'])}
    vs=json.load(open(ROOT/'ac_look.json'))['view_shapes']
    # Include all transitions in the authored view weights, not just the four
    # turnaround cameras. Unique weights share collision calculations.
    states=set()
    for yaw in np.arange(-180,181,2):
        w=[]
        for k in offs:
            if k in vs:
                mid,a,b=vs[k]; u=np.clip((abs((yaw-mid+180)%360-180)-a)/(b-a),0,1)
                w.append(round(1-u*u*(3-2*u),5))
            else:w.append(0)
        states.add(tuple(w))
    # Keep skinned bounds of the original head so the full-body shadow pass
    # retains its depth precision. Include the extent of every morph endpoint.
    j=glb.get(p['attributes']['JOINTS_0']); w=glb.get(p['attributes']['WEIGHTS_0'])
    lo=np.zeros_like(v)-100;hi=np.zeros_like(v)+100
    for joint in np.unique(j[w>0]):
        hit=((j==joint)&(w>0)).any(1)
        lo[hit]=np.maximum(lo[hit],original[hit].min(0));hi[hit]=np.minimum(hi[hit],original[hit].max(0))
    total_lo=np.min([original.min(0)]+[(original+o).min(0) for o in offs.values()],axis=0)
    total_hi=np.max([original.max(0)]+[(original+o).max(0) for o in offs.values()],axis=0)
    for o in offs.values():
        lo=np.maximum(lo,total_lo-o);hi=np.minimum(hi,total_hi-o)
    # Restrict numerical drift at source-grid rounding boundaries.
    lo=np.minimum(original,lo);hi=np.maximum(original,hi)
    out=np.clip(v,lo,hi)
    if fringe['name']=='fringe' and i==1:return out
    from rom import glbpose
    d=glbpose.load(str(ROOT/'build/oc5u.glb'),meshes=['none'])
    poses=[]
    for axis in range(3):
        for angle in [-18,-15,15,18]:
            e=[0,0,0];e[axis]=angle
            mat=glbpose.bone_mats(d,{n:e for n in d['jnames'] if n.startswith(('CurlNape','CurlTemple'))})
            mat=np.einsum('nk,nkij->nij',w,mat[j])
            poses.append(mat)
    off=[sum((o*k for o,k in zip(offs.values(),s) if k),start=np.zeros_like(v)) for s in states]
    # Precompute which head-space samples can reach the cap. At most 18°
    # groom motion, with head rotation factored out as a common rigid transform.
    tree=cKDTree(v)
    live=[(delta,None) for delta in off]
    for yaw in (-92,0,92):
        delta=np.zeros_like(v)
        for k,o in offs.items():
            if k not in vs:continue
            mid,a,b=vs[k];u=np.clip((abs((yaw-mid+180)%360-180)-a)/(b-a),0,1)
            delta+=(1-u*u*(3-2*u))*o
        for mat in poses:live.append((delta,mat))
    for it in range(45):
        ids=set()
        for delta,mat in live:
            pos=out+delta
            if mat is not None:
                pos=np.einsum('nij,nj->ni',mat[:,:3,:3],pos)+mat[:,:3,3]
            res=fcl.CollisionResult()
            fcl.collide(cap_bvh,bvh(pos,f),fcl.CollisionRequest(num_max_contacts=30000,enable_contact=True),res)
            ids.update(c.b2 for c in res.contacts)
        if not ids:break
        hit=np.unique(f[list(ids)])
        nearest=cKDTree(v[hit]).query(v)[0]
        heat=np.exp(-(nearest/.007)**2)
        # Roots intersecting the bill retreat toward the skull and down.
        dr=np.column_stack([-.32*out[:,0],np.full(len(v),-.057),-.40*out[:,2]])
        dr/=np.linalg.norm(dr,axis=1,keepdims=True)
        out=np.clip(out+.0024*heat[:,None]*dr,lo,hi)
    print('collision relaxation',it,'remaining triangles',len(ids),'max mm',1000*np.linalg.norm(out-v,axis=1).max(),flush=True)
    return out
