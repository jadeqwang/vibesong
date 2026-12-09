"""Change the animation bind while reproducing each planted vertex in one shared stance."""
from stance import *
from male.xcc_glb import GLB as Binary,NC
sys.path.insert(0,str(HERE/'boot'))
from boot_patch import apply_boot
def main(tag,src,wide,camera_file):
    x=np.loadtxt(HERE/'build/ac9x_fit.txt')
    narrow=stance(x);desired={}
    # Preserve Charlie's original motion-space leg alignment. Additional abduction
    # clears the cross-step in the production walk/strum clip.
    for sign,s in zip([-1,1],sides):
        up=rot([0,0,sign*wide]);leg=rot([-3,0,0])
        desired[s+'UpLeg']=up
        desired[s+'Leg']=up@leg
        desired[s+'Foot']=np.eye(3)
    glb=HERE/f'build/{src}.glb';d=glbpose.load(str(glb),meshes=['boots_work'])
    b=Binary(glb);print(apply_boot(b))
    skin=b.J['skins'][0];G=d['Grest'];J=d['jnames'];parent=d['jparent']
    ordered=sorted(range(len(J)),key=lambda i:glbpose._depth(d,i))
    D=np.tile(np.eye(4),(len(J),1,1));nrot={};widepos=G[:,:3,3].copy();neutral={}
    for j in ordered:
        p=parent[j];n=J[j];pR=nrot.get(p,np.eye(3));nrot[j]=pR@rot(narrow.get(n,[0,0,0]))
        prev=D[p].copy() if p>=0 else np.eye(4);o=G[j,:3,3]
        widepos[j]=prev[:3,:3]@o+prev[:3,3]
        if n in desired:
            r=desired[n]@nrot[j].T;D[j,:3,:3]=r;D[j,:3,3]=widepos[j]-r@o
            # Viewer rotations are in model axes with the parent's increment applied first.
            neutral[n]=euler(prev[:3,:3]@r.T)
        else:D[j]=prev
    NC['MAT4']=16
    ai=skin['inverseBindMatrices'];ib=b.get(ai).reshape(-1,4,4).transpose(0,2,1).copy()
    for j in ordered:
        p=parent[j];delta=widepos[j]-G[j,:3,3]
        if np.linalg.norm(delta)<1e-9:continue
        ib[j,:3,3]-=ib[j,:3,:3]@delta
        dp=widepos[p]-G[p,:3,3];node=b.J['nodes'][skin['joints'][j]]
        node['translation']=(node['translation']+np.linalg.solve(G[p,:3,:3],delta-dp)).tolist()
    b.put(ai,ib.transpose(0,2,1).reshape(-1,16))
    inv=np.linalg.inv(D);done=set()
    for m in b.J['meshes']:
        for pr in m['primitives']:
            a=pr['attributes'];pi=a['POSITION']
            if pi in done or 'JOINTS_0' not in a:continue
            done.add(pi);v=b.get(pi)
            if v[:,1].min()>1.13:continue
            js=b.get(a['JOINTS_0']);ws=b.get(a['WEIGHTS_0']).astype(float)
            if ws.max()>1:ws/=np.iinfo(b.get(a['WEIGHTS_0']).dtype).max
            touched=(((np.abs(D-np.eye(4)).max((1,2))>1e-9)[js])&(ws>0)).any(1)
            if not touched.any():continue
            A=np.einsum('nk,nkij->nij',ws[touched],inv[js[touched]])
            M=A[:,:3,:3];v[touched]=np.linalg.solve(M,(v[touched]-A[:,:3,3])[:,:,None])[:,:,0]
            b.put(pi,v)
            if 'NORMAL' in a:
                n=b.get(a['NORMAL']);q=np.einsum('nji,nj->ni',M,n[touched])
                n[touched]=q/np.maximum(1e-12,np.linalg.norm(q,axis=1,keepdims=True));b.put(a['NORMAL'],n)
    shs=json.loads((HERE/'build'/camera_file).read_text())
    for sh in shs:sh['pose'].update(neutral)
    turn=json.loads((HERE/'build/ac9x_turn.json').read_text())
    for sh in turn:sh['pose']=shs[0]['pose']
    (HERE/f'build/{tag}_views.json').write_text(json.dumps(shs,indent=1)+'\n')
    (HERE/f'build/{tag}_turn.json').write_text(json.dumps(turn,indent=1)+'\n')
    # Export a named glTF standing animation; users of standard animation libraries
    # can select exactly the pose in the registration-independent turntable.
    def accessor(arr,ty):
        arr=np.asarray(arr,dtype='<f4')
        while len(b.bin)%4:b.bin.append(0)
        off=len(b.bin);buf=arr.tobytes();b.bin.extend(buf)
        idx=len(b.J['bufferViews']);b.J['bufferViews'].append(dict(buffer=0,byteOffset=off,byteLength=len(buf)))
        q=dict(bufferView=idx,componentType=5126,count=len(arr),type=ty)
        if ty=='SCALAR':q.update(min=[0],max=[1])
        k=len(b.J['accessors']);b.J['accessors'].append(q);return k
    time=accessor([0,1],'SCALAR');channels=[];samplers=[]
    for name,eu in shs[0]['pose'].items():
        if name not in J:continue
        j=J.index(name);ni=skin['joints'][j];node=b.J['nodes'][ni]
        gR=Rotation.from_matrix(G[j,:3,:3]);l=Rotation.from_quat(node.get('rotation',[0,0,0,1]))
        q=(l*gR.inv()*Rotation.from_matrix(rot(eu))*gR).as_quat()
        out=accessor([q,q],'VEC4');channels.append(dict(sampler=len(samplers),target=dict(node=ni,path='rotation')));samplers.append(dict(input=time,output=out,interpolation='LINEAR'))
    b.J['animations'].append(dict(name='Charlie_Standing',channels=channels,samplers=samplers))
    b.J['buffers'][0]['byteLength']=len(b.bin)
    sys.path.insert(0,str(HERE/'chest'))
    from waistband_patch import apply_waistband
    print(apply_waistband(b))
    b.save(HERE/f'build/{tag}.glb')
if __name__=='__main__':main(sys.argv[1],sys.argv[2],float(sys.argv[3]),sys.argv[4])
