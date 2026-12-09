"""Measure the real panel domains on the exported standing and guitar meshes."""
from pathlib import Path
import json,sys
import cv2,numpy as np
from ab_build import GLB
from ab_fabric import write,image_ref
from capmeasure import caps,spans
from am_posed_caps import measure
from am_review import guitar
from xmg_rig import Rig

def mask(tag):
    g=GLB(f'build/{tag}.glb');pic=np.zeros((32,64,3),np.uint8)
    pic[:,:32]=(0,0,255);pic[:,32:]=(0,255,0)
    write(g,image_ref(g,'MaxShirt'),pic);g.save(f'build/{tag}_mask.glb')

def report(tag):
    folder=Path('audit')/tag/'basebody'
    widths=caps(Path('audit')/(tag+'_mask')/'basebody')
    current=spans(folder);base=spans('../opus_max4/audit/om42a/basebody')
    gp=tag+'g';patch=np.load(f'tmp/sleeve_{gp}_panels.npy')
    pose=json.loads(Path('../astra_max3/build/am59_pose.json').read_text())['pose']
    shots=json.loads(Path('../astra_max3/audit/am59_match.json').read_text())
    rig=Rig(f'build/{gp}.glb',meshes=('MaxShirt',));f=rig.M['MaxShirt']['F']
    q=rig.skin('MaxShirt',pose)
    result={}
    for i,(v,(_,im)) in enumerate(guitar(Path('audit')/gp/'match','torso').items()):
        row=measure(im,v,False)['rows'][1];cam=shots[i];posed=q-cam['target']
        angle=np.radians(cam['yaw']);u=[np.cos(angle),0.,-np.sin(angle)]
        depth=posed@[np.sin(angle),0.,np.cos(angle)]
        xy=np.c_[250+posed@u*470/cam['ortho'],235-posed[:,1]*470/cam['ortho']]
        panel=np.zeros((470,500),'uint8')
        for fi in np.argsort(depth[f].mean(1)):
            cv2.fillConvexPoly(panel,np.rint(xy[f[fi]]*16).astype('int32'),int(patch[fi]==1),shift=4)
        cols=np.flatnonzero(panel[row,:170])
        result[v]=int(cols.max()-cols.min()+1)
    r=dict(standing_caps=widths,standing_spans=current,base_spans=base,guitar_caps=result)
    Path('audit/sleeve_'+tag+'_measures.json').write_text(json.dumps(r,indent=2));print(r)
if __name__=='__main__':{'mask':mask,'report':report}[sys.argv[1]](sys.argv[2])
