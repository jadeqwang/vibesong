"""Bake one fitted standing pose into the mesh and bind positions, preserving joint axes."""
from stance import *
from male.xcc_glb import GLB as Binary, NC
import argparse
def build(tag,chest):
    x=np.loadtxt(HERE/'build/ac9x_fit.txt')
    pose=stance(x);b=Binary(GLB);d=data
    # Model-space correction at rest, including descendants of each edited leg.
    G=d['Grest']; order=sorted(range(len(G)),key=lambda i:glbpose._depth(d,i)); T={};new=G.copy()
    for j in order:
        n=d['jnames'][j];parent=d['jparent'][j];g=T.get(parent,np.eye(4));o=G[j,:3,3].copy();o[1]+=warp(o[1],x[14:16])
        if n in pose:
            q=np.eye(4);q[:3,:3]=rot(pose[n]);q[:3,3]=o-q[:3,:3]@o;g=g@q
        T[j]=g;new[j,:3,3]=g[:3,:3]@o+g[:3,3]
    boots=skin(x,pose)['boots_work'];floor=np.array([boots[inds['boots_work',i][0],1].min() for i in range(2)])
    def correction(v):
        # A sole is grounded exactly; the last millimetres taper out above the shin.
        return -floor[(v[:,0]>0).astype(int)]*np.clip((.44-v[:,1])/.28,0,1)
    new[:,1,3]+=correction(G[:,:3,3])
    NC['MAT4']=16
    skinj=b.J['skins'][0];ib=skinj['inverseBindMatrices'];ibm=b.get(ib).reshape(-1,4,4).transpose(0,2,1).copy()
    for j in order:
        delta=new[j,:3,3]-G[j,:3,3]
        if np.linalg.norm(delta)<1e-10:continue
        # Translation-only rebind retains the exact original inverse-bind orientation.
        ibm[j,:3,3]-=ibm[j,:3,:3]@delta
        par=d['jparent'][j];node=b.J['nodes'][skinj['joints'][j]]
        pdelta=new[par,:3,3]-G[par,:3,3] if par>=0 else np.zeros(3)
        local_delta=np.linalg.solve(G[par,:3,:3],delta-pdelta)
        node['translation']=(np.asarray(node.get('translation',[0,0,0]))+local_delta).tolist()
    b.put(ib,ibm.transpose(0,2,1).reshape(-1,16))
    done=set();changed={}
    for m in b.J['meshes']:
        for pr in m['primitives']:
            a=pr['attributes'];pos=a['POSITION']
            if pos in done or 'JOINTS_0' not in a:continue
            done.add(pos);v=b.get(pos).astype(float)
            if v[:,1].min()>.813:continue
            j=b.get(a['JOINTS_0']);w=b.get(a['WEIGHTS_0']).astype(float)
            if w.max()>1:w/=np.iinfo(b.get(a['WEIGHTS_0']).dtype).max
            v0=v.copy();v[:,1]+=warp(v0[:,1],x[14:16])
            mat=np.array([T[z] for z in range(len(G))])
            M=np.einsum('nk,nkij->nij',w,mat[j]);nond=np.logical_or(abs(v[:,1]-v0[:,1])>1e-10,np.any((abs(mat-np.eye(4)).max((1,2))[j]>1e-8)&(w>0),axis=1))
            out=np.einsum('nij,nj->ni',M[:,:3,:3],v)+M[:,:3,3];out[:,1]+=correction(v0)
            v0[nond]=out[nond];b.put(pos,v0);changed[pos]=int(nond.sum())
            # Inverse transpose of blended local affine plus vertical proportion gradient.
            if 'NORMAL' in a:
                nr=b.get(a['NORMAL']);de=(warp(v[:,1]+.00001,x[14:16])-warp(v[:,1]-.00001,x[14:16]))/.00002
                lm=M[nond,:3,:3].copy();lm[:,:,1]*=(1+de[nond,None]);norm=np.linalg.solve(lm.transpose(0,2,1),nr[nond,:,None])[:,:,0]
                nr[nond]=norm/np.maximum(np.linalg.norm(norm,axis=1,keepdims=True),1e-10);b.put(a['NORMAL'],nr)
    if chest:
        sys.path.insert(0,str(HERE/'chest'))
        from chest_patch import apply_chest
        print(apply_chest(b))
    b.save(HERE/f'build/{tag}.glb')
    shots=[]
    for old in views:
        i=int(old['name'][-1]);c=cam_for(i,x);sh=copy.deepcopy(old)
        sh['pose']={k:v for k,v in old['pose'].items() if any(n in k for n in ('Arm','Hand'))}
        for k in ('yaw','pitch','roll'):sh[k]=c[k]
        if not sh['name'].startswith('bootclose'):sh.update(target=c['target'],ortho=c['ortho'])
        else:sh['target']=[0,.105,.04]
        shots.append(sh)
    (HERE/f'build/{tag}_views.json').write_text(json.dumps(shots,indent=1)+'\n')
    # Fixed orthographic lens, camera elevation, target and full neutral standing pose.
    turn=[dict(shots[0],name=f'ac9x_turn_{i}',yaw=y,pitch=4,roll=0,target=[0,.825,.005],ortho=1.94,res=[400,1024]) for i,y in enumerate(range(0,360,45))]
    (HERE/'build/ac9x_turn.json').write_text(json.dumps(turn,indent=1)+'\n')
    print('changed vertex counts',changed,'ground correction',floor)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('tag');p.add_argument('--chest',action='store_true');a=p.parse_args();build(a.tag,a.chest)
