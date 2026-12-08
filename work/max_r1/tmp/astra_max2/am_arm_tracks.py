"""Keep the small arm weights of the approved neck on their original hold rotations."""
import json,sys
from pathlib import Path
import numpy as np
from xmg_rig import Rig,eul2q
from ag_binary import replace_accessor

def isolate(src,pose_file,out,pose_out):
    rig=Rig(src,meshes=());glb=rig.g;skin=glb.J['skins'][0];nodes=glb.J['nodes']
    pose=json.loads(Path(pose_file).read_text())
    ref=json.loads(Path('../astra_guitar/build/ag14_pose.json').read_text())['pose']
    inv=skin['inverseBindMatrices'];matrices=list(glb.get(inv))
    remap={}
    for side in ('Left','Right'):
        arm=side+'Arm';driver=arm+'Fret'
        joint=rig.bi[arm];arm_node=skin['joints'][joint];node=nodes[arm_node]
        index=len(nodes);remap[joint]=len(skin['joints'])
        nodes.append(dict(name=driver,children=list(node['children'])))
        node['children']=[index];skin['joints'].append(index);matrices.append(matrices[joint])
        old=eul2q(ref[arm]);playing=eul2q(pose['pose'][arm])
        y,x,z=(old.inv()*playing).as_euler('YXZ',degrees=True)
        pose['pose'][driver]=[x,y,z];pose['pose'][arm]=ref[arm]
    replace_accessor(glb,inv,np.asarray(matrices))
    # The existing Body mesh contains the face and upper neck. Preserve every
    # joint and attribute of that mesh. Limb and prop skin inherit the extra
    # hold rotation. With the clip off the two new joints are identity.
    touched=set()
    for mesh in glb.J['meshes']:
        if mesh['name'] in ('Body','MaxNeckTop'):continue
        for primitive in mesh['primitives']:
            key=primitive.get('attributes',{}).get('JOINTS_0')
            if key is None or key in touched:continue
            touched.add(key);indices=glb.get(key);orig=indices.copy()
            for a,b in remap.items(): indices[orig==a]=b
            if not np.array_equal(indices,orig):glb.put(key,indices)
    glb.save(out);Path(pose_out).write_text(json.dumps(pose,indent=1))
if __name__=='__main__':isolate(*sys.argv[1:])
