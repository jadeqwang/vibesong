"""Preserve the oc02 texture at every atlas bin detected in a mixed face-edge pixel."""
import json,sys
from pathlib import Path
import cv2
import numpy as np
from tiles import indices
from ac_fabric import image_for,put_image
from male.xcc_glb import GLB
P=Path('tmp/bins');P.mkdir(exist_ok=True)
def prepare():
    l=json.load(open('ac_look.json'));l['Charlie_Ringlets']={'_shader':'uv_bins'}
    (P/'look.json').write_text(json.dumps(l))
    rows=list(indices())
    for k in range(0,len(rows),2):
        lines=[]
        for sh,_ in rows[k:k+2]:
            for i in range(12):
                lines.append(dict(sh,name=sh['name']+f'_{i}',look={'Charlie_Ringlets':{'phase':i}}))
        (P/f'batch{k//2}.json').write_text(json.dumps([dict(lines[0],name='settle')]+lines))
def build(source_tag="ac4b", dest_tag="ac4f"):
    b=GLB(f"build/{source_tag}.glb");img=image_for(b,'Charlie_Ringlets');h,w=img.shape[:2]
    safe=image_for(GLB('build/ac4c.glb'),'Charlie_Ringlets');block=np.zeros((h,w),np.uint8)
    for sh,mask in indices(source_tag):
        k=sh['name'];zone=cv2.dilate(mask.astype('uint8'),np.ones((5,5),np.uint8)).astype(bool)
        frames=np.array([cv2.imread(str(P/f'{k}_{i}.png'))[zone,::-1].astype(int) for i in range(12)])
        active=(frames[1:]-frames[0:1]).transpose(1,0,2).reshape(-1,33)>1
        for row in active:
            for u in np.where(row[:16])[0]:
                for v in np.where(row[16:32])[0]:
                    block[v*h//16:(v+1)*h//16,u*w//16:(u+1)*w//16]=1
    dt=cv2.distanceTransform(1-block,cv2.DIST_L2,cv2.DIST_MASK_PRECISE)
    g=np.clip((dt-12)/15,0,1)[:,:,None];g=g*g*(3-2*g)
    tex=np.rint(safe.astype(float)+(img.astype(float)-safe)*g).astype('uint8')
    put_image(b,'Charlie_Ringlets',tex);b.save(f'build/{dest_tag}.glb');print('protected tiles',block.sum()/(w*h/256))
if __name__=='__main__':
    if sys.argv[1]=='prepare':prepare()
    else:build(*sys.argv[2:])
