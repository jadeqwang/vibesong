"""Narrow the front guitar apertures and move the near quarter-view iris on its existing insert."""
import io,sys,json
from pathlib import Path
from PIL import Image
import numpy as np
from xmg_rig import Rig
from am43_fit import Layers
from am42_eye import eyes,build_insert
from am49_optics import attach
from ag_binary import append_bytes
import xmc_glbappend2 as append

base=Path('../astra_max2')
front={
 'RightEye': ([(203,190),(213,179),(232,171),(270,169),(303,178),(312,191),(312,220),(295,230),(260,233),(230,225),(208,209)],
 [209,218,237,263,282,298,307],[193,193,192,189,188,190,197],[193,200,211,217,215,208,197],[276,202,20.5,22,-.20]),
 'LeftEye': ([(400,206),(410,190),(430,178),(465,165),(485,164),(489,174),(484,199),(469,220),(437,227),(403,224)],
 [406,414,431,447,463,476,484],[210,204,197,192,188,182,177],[210,214,216,213,205,192,177],[449,196,16,21,-.24])}
class Front(Layers):
    def rays(self,uv,yaw=0):return super().rays(uv,0)

def encode(im):
    b=io.BytesIO();im.save(b,'PNG');return b.getvalue()

def build(src,dst):
    pose=str(base/'build/am49_pose.json');S=Layers(src,pose)
    # Keep the existing quarter-view mesh, joint weights and all far-eye pixels.
    eyes['RightEye'][-1][0]=323.0
    _,_,quarter=build_insert(S,'RightEye',np.asarray(Image.open(base/'audit/am40/probe/eye_-16_0_body.png').convert('RGB')))
    parts=[];goals={};images=[];S=Front(src,pose)
    im=np.asarray(Image.open(base/'audit/am40/probe/eye_0_0_body.png').convert('RGB'))
    for side,shape in front.items():
        eyes[side]=shape
        part,rest,tex=build_insert(S,side,im)
        part['name']='MaxFrontHold'+side;part['material']['name']='JadeLashPaintAaw1BridgeFrontHold'+side
        # The native renderer selects the front template by source normal and UV band.
        A=(S.r.mats(S.pose)[part['J']]*part['W'][:,:,None,None]).sum(1)[:,:3,:3]
        normals=np.linalg.solve(A,np.broadcast_to([[0.],[0.],[1.]],(len(A),3,1)))[:,:,0]
        part['N']=normals/np.linalg.norm(normals,axis=1)[:,None]
        part['UV'][:,0]+=1
        part['material']['tex']=len(images);images.append((part['name'],encode(tex)))
        parts.append(part);goals[part['name']]=rest
    temp='tmp/front_parts.glb';append.append(src,temp,parts,images)
    g=Rig(temp,meshes=()).g;clip=next(a for a in g.J['animations'] if a['name']=='Max Guitar Hold')
    mat=next(m for m in g.J['materials'] if m['name']=='JadeLashPaintAaw1BridgeMaxHoldRightEye')
    ti=mat['pbrMetallicRoughness']['baseColorTexture']['index'];g.J['images'][g.J['textures'][ti]['source']]['bufferView']=append_bytes(g,encode(quarter))
    for i,node in enumerate(g.J['nodes']):
        if node.get('name') not in goals:continue
        m=g.J['meshes'][node['mesh']];p=m['primitives'][0]
        attach(g,m,i,clip,[goals[node['name']]-g.get(p['attributes']['POSITION'])])
    g.save(dst)
if __name__=='__main__':build(*sys.argv[1:])
