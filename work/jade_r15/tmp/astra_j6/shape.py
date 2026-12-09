"""Smooth cloth/body displacements, with normals transformed by the inverse Jacobian."""
import numpy as np
from jbglb import xs

def smooth(t):
    t = np.clip(t,0,1)
    return t*t*(3-2*t)

def deform(g, mesh, field):
    p = g.attr(mesh,'POSITION')
    q = field(p.astype(float))
    normals = g.attr(mesh,'NORMAL')
    moved = np.any(np.abs(q-p)>1.e-9, axis=1)
    if not moved.any():
        return
    eye = np.eye(3)*1.e-5
    sel = p[moved].astype(float)
    jac = np.stack([(field(sel+axis)-field(sel-axis))/(2.e-5) for axis in eye], axis=2)
    n = np.linalg.solve(jac.transpose(0,2,1),normals[moved,:,None])[:,:,0]
    normals[moved] = n/np.linalg.norm(n,axis=1)[:,None]
    g.put_attr(mesh,'POSITION',q.astype('f'))
    g.put_attr(mesh,'NORMAL',normals)

def pocket_field(p):
    x,y,z = p.T
    thigh = smooth((y-.42)/.065)*smooth((.78-y)/.06)
    calf = smooth((y-.12)/.06)*smooth((.39-y)/.065)
    # Move pants and straps together only on the outer faces of the two bellows.
    # Thigh tapers towards the hip; the calf is wider over the boot.
    outer = smooth((abs(x)-(.130+.060*(.77-y)))/.077)
    q=p.copy()
    q[:,0]-=np.sign(x)*outer*(.014*thigh+.012*calf)
    return q

def pockets(g):
    for mesh in ('JadePants2','JadeCargoWebbing'):
        deform(g,mesh,pocket_field)

def foot_field(p):
    q=p.copy()
    q[:,2]-=.041*smooth((.415-p[:,1])/.27)
    return q

def feet(g):
    for mesh in ('JadeBody','JadePants2','JadeShoes2','JadeShoeSole','JadeCargoWebbing'):
        deform(g,mesh,foot_field)
    nodes=g.J['nodes']
    glob=xs.node_globals(g.J)
    parent={c:i for i,n in enumerate(nodes) for c in n.get('children',[])}
    skin=g.J['skins'][0]
    ibm=g.get(skin['inverseBindMatrices']).reshape(-1,4,4).copy()
    for k,j in enumerate(skin['joints']):
        name=nodes[j]['name']
        if name.endswith(('Foot','ToeBase')):
            new=glob[j].copy()
            new[2,3]-=.041
            if name.endswith('Foot'):
                nodes[j]['translation']=(np.linalg.inv(glob[parent[j]])@new)[:3,3].tolist()
            ibm[k]=np.linalg.inv(new).T
    g.put(skin['inverseBindMatrices'],ibm.reshape(-1,16))
    actual=xs.node_globals(g.J)
    for k,j in enumerate(skin['joints']):
        assert np.allclose(actual[j] @ ibm[k].T, np.eye(4), atol=1e-4)
