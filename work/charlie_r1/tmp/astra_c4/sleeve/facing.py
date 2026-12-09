"""Sew a skinned return at each sleeve opening on the original tee material."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from male.xcc_glb import GLB

def append_accessor(b, previous, values):
    old = b.J['accessors'][previous]
    old_view = b.J['bufferViews'][old['bufferView']]
    v = np.ascontiguousarray(values)
    b.bin.extend(bytes(-len(b.bin)%4))
    b.J['bufferViews'].append(dict(buffer=0,byteOffset=len(b.bin),byteLength=v.nbytes,target=old_view['target']))
    b.bin.extend(v.tobytes())
    a = dict(old,bufferView=len(b.J['bufferViews'])-1,count=len(v),byteOffset=0)
    if 'min' in a:
        a.update(min=v.min(0).tolist(),max=v.max(0).tolist())
    b.J['accessors'].append(a)
    b.J['buffers'][0]['byteLength']=len(b.bin)
    return len(b.J['accessors'])-1

def sew(src, out, pinch=.013):
    b=GLB(src)
    p=next(m for m in b.J['meshes'] if m['name']=='suit04_tee')['primitives'][0]
    A=p['attributes'];v=b.get(A['POSITION']);tri=b.get(p['indices']).reshape(-1,3)
    _,weld=np.unique(np.round(v,6),axis=0,return_inverse=True);weld=weld.ravel()
    edge=tri[:,[0,1,1,2,2,0]].reshape(-1,2)
    _,eid,counts=np.unique(np.sort(weld[edge],axis=1),axis=0,return_inverse=True,return_counts=True)
    hem=edge[(counts[eid.ravel()]==1)&(np.abs(v[edge[:,0],0])>.19)]
    idx,remap=np.unique(hem,return_inverse=True);q=remap.reshape(-1,2)
    coords=v[idx].copy()
    # This is a tucked seam allowance. Its inside narrows towards the arm
    # and extends up the sleeve, ending behind the existing upper arm.
    radial=coords.copy();up=coords.copy()
    for sign in (-1,1):
        select=coords[:,0]*sign>0
        axis=np.array([sign*.14532757,-.16621865,-.00194716])
        axis/=np.linalg.norm(axis)
        relative=coords[select]-coords[select].mean(0)
        rays=relative-np.outer(relative@axis,axis)
        radial[select]=rays/np.linalg.norm(rays,axis=1,keepdims=True)
        up[select]=-axis
    rings=[coords,coords+.001*up-.002*radial,coords+.010*up-pinch*radial,coords+.022*up-(pinch+.003)*radial]
    offset=len(v);count=len(idx)
    faces=[]
    for i in range(len(rings)-1):
        curr=offset+i*count+q;nxt=curr+count
        faces.extend([np.c_[curr[:,1],curr[:,0],nxt[:,0]],np.c_[curr[:,1],nxt[:,0],nxt[:,1]]])
    f=np.vstack(faces)
    newv=np.vstack([v,*rings]).astype(v.dtype)
    newn=np.zeros_like(newv)
    n=np.cross(newv[f[:,1]]-newv[f[:,0]],newv[f[:,2]]-newv[f[:,0]])
    for k in range(3):np.add.at(newn,f[:,k],n)
    newn=newn[offset:];newn/=np.maximum(np.linalg.norm(newn,axis=1,keepdims=True),1e-12)
    for key,acc in list(A.items()):
        original=b.get(acc)
        if key=='POSITION':values=newv
        elif key=='NORMAL':values=np.vstack([original,newn])
        else:values=np.vstack([original,*[original[idx] for _ in rings]])
        A[key]=append_accessor(b,acc,values)
    p['indices']=append_accessor(b,p['indices'],np.vstack([tri,f]).astype(tri.dtype).reshape(-1,1))
    b.save(out)
    print(f'{len(hem)} cuff edges, {len(f)} new faces, {len(newv)-len(v)} new vertices')
if __name__=='__main__':sew(*sys.argv[1:3],*[float(x) for x in sys.argv[3:]])
