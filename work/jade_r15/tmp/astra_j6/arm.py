"""Rest-pose adjustment to the left arm, with its existing vertex weights and inverse binds."""
import numpy as np
from scipy.spatial.transform import Rotation
from jbglb import xs
from shape import smooth

def backward(g):
    nodes=g.J['nodes'];idx={n['name']:i for i,n in enumerate(nodes) if 'name' in n}
    parent={c:i for i,n in enumerate(nodes) for c in n.get('children',[])}
    G=xs.node_globals(g.J);skin=g.J['skins'][0];joints=skin['joints']
    def about(j, angle):
        m=np.eye(4);m[:3,:3]=Rotation.from_euler('x',angle,degrees=True).as_matrix()
        pivot=G[j][:3,3];m[:3,3]=pivot-m[:3,:3]@pivot
        return m
    upper=idx['LeftArm'];fore=idx['LeftForeArm']
    tr={}
    def descend(j,mat):
        tr[j]=mat
        for child in nodes[j].get('children',[]):descend(child,mat)
    m=about(upper,9)
    descend(upper,m);descend(fore,m@about(fore,-13))
    new={j:mat@G[j] for j,mat in tr.items()}
    for j in (upper,fore):
        local=np.linalg.inv(new.get(parent[j],G[parent[j]]))@new[j]
        nodes[j]['rotation']=Rotation.from_matrix(local[:3,:3]).as_quat().tolist()
        nodes[j]['translation']=local[:3,3].tolist()
    ibm=g.get(skin['inverseBindMatrices']).reshape(-1,4,4)
    for k,j in enumerate(joints):
        if j in tr:ibm[k]=np.linalg.inv(new[j]).T
    g.put(skin['inverseBindMatrices'],ibm.reshape(-1,16))
    actual=xs.node_globals(g.J)
    assert all(np.allclose(actual[j]@ibm[k].T,np.eye(4),atol=1e-4) for k,j in enumerate(joints))
    transforms=np.stack([tr.get(j,np.eye(4)) for j in joints])
    for name in ('JadeBody','JadeJacket2'):
        p=g.attr(name,'POSITION');norm=g.attr(name,'NORMAL');joint=g.attr(name,'JOINTS_0')
        w=g.attr(name,'WEIGHTS_0').astype(float);w/=np.maximum(w.sum(1,keepdims=True),1.e-12)
        fraction=smooth((1.26-p[:,1])/.06)
        if name=='JadeJacket2':
            uv=g.attr(name,'TEXCOORD_0')
            fraction*=(uv[:,1]>.499)&(uv[:,0]<.5)
        active=(fraction>0)&np.any(np.isin(joint,[k for k,j in enumerate(joints) if j in tr])&(w>0),axis=1)
        mat=np.einsum('vk,vkij->vij',w[active],transforms[joint[active]])
        mix=fraction[active,None,None]
        mat=mix*mat+(1-mix)*np.eye(4)[None,:,:]
        p[active]=(mat[:,:3,:3]@p[active,:,None])[:,:,0]+mat[:,:3,3]
        n=(np.linalg.inv(mat[:,:3,:3]).transpose(0,2,1)@norm[active,:,None])[:,:,0]
        norm[active]=n/np.linalg.norm(n,axis=1)[:,None]
        g.put_attr(name,'POSITION',p);g.put_attr(name,'NORMAL',norm)
