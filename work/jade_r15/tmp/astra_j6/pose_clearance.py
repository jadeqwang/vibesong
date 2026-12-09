"""Use the actual GLB bind matrices and weights for upper-sleeve clearance under Opus's ROM poses."""
from panels import *
from splice import Splice
from jbglb import xs
from scipy.spatial.transform import Rotation
import trimesh,json
POSES={'rest':{},'arms_abduct70':{'LeftArm':('z',70),'RightArm':('z',-70)},
       'arms_forward80':{'LeftArm':('x',-80),'RightArm':('x',-80)},
       'elbows90':{'LeftForeArm':('x',-90),'RightForeArm':('x',-90)},
       'twist25':{'Spine1':('y',25)},'lean_side15':{'Spine':('z',-15)}}
def test(tag):
    g=Splice('build/'+tag+'.glb');J=g.J;skin=J['skins'][0];joints=skin['joints']
    glob=xs.node_globals(J);nodes=J['nodes'];par={ch:i for i,node in enumerate(nodes) for ch in node.get('children',[])}
    base=Splice('build/base.glb')
    b='JadeBody';cl='JadeJacket2';p0=base.attr(cl,'POSITION');uv=base.attr(cl,'TEXCOORD_0')
    sel=np.flatnonzero((uv[:,1]>.499)&(uv[:,0]<.5)&(p0[:,1]>1.015)&(p0[:,1]<1.25))
    result={}
    for name,angs in POSES.items():
        cache={}
        def mat(j):
            if j in cache:return cache[j]
            pivot=glob[j][:3,3];m=np.eye(4)
            if nodes[j]['name'] in angs:
                axis,ang=angs[nodes[j]['name']];m[:3,:3]=Rotation.from_euler(axis,ang,degrees=True).as_matrix();m[:3,3]=pivot-m[:3,:3]@pivot
            cache[j]=mat(par[j])@m if j in par else m
            return cache[j]
        transforms=np.stack([mat(j) for j in joints])
        def points(mesh,ii):
            w=g.attr(mesh,'WEIGHTS_0')[ii].astype(float);w/=np.maximum(w.sum(1,keepdims=True),1.e-12)
            m=np.einsum('vk,vkij->vij',w,transforms[g.attr(mesh,'JOINTS_0')[ii]])
            return (m[:,:3,:3]@g.attr(mesh,'POSITION')[ii,:,None])[:,:,0]+m[:,:3,3]
        verts=points(b,slice(None));tm=trimesh.Trimesh(verts,g.attr(b,'indices'),process=False)
        pts=points(cl,sel);ds=[]
        for start in range(0,len(pts),256):
            cur=pts[start:start+256];cp,d,tid=trimesh.proximity.closest_point(tm,cur)
            signed=((cur-cp)*tm.face_normals[tid]).sum(1)
            ds.extend(signed[(signed<-.001)&(d<.04)])
        result[name]=dict(vertices=len(pts),flags=len(ds),worst_mm=round(-min(ds)*1000,2) if ds else 0)
    return result
if __name__=='__main__':
    print(json.dumps({tag:test(tag) for tag in sys.argv[1:]},indent=1))
