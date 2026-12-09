"""Store lossless pixel masks for the canonical 14-view comparison."""
import json
import sys
from pathlib import Path
import cv2
import numpy as np
from scipy.ndimage import binary_fill_holes

def face(im):
    lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(int)
    skin=(lab[...,1]-128>9)&(lab[...,0]>90)&(lab[...,2]-128>12)
    small=np.ones((3,3),np.uint8)
    skin=cv2.morphologyEx(skin.astype('uint8'),cv2.MORPH_OPEN,small)
    _,labels,stats,_=cv2.connectedComponentsWithStats(skin)
    largest=1+np.argmax(stats[1:,4])
    closed=cv2.morphologyEx((labels==largest).astype('uint8'),cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
    return binary_fill_holes(closed>0)

for tag in sys.argv[1:]:
    folder=Path('view')/'changed_pixels'/tag;folder.mkdir(parents=True,exist_ok=True)
    res=json.loads(Path(f'metric/out/{tag}/faceproof.json').read_text());audit={}
    assert len(res)==14
    for name,counts in res.items():
        a,b=[cv2.imread(f'metric/out/{t}/{name}.png') for t in ('oc5u',tag)]
        above=(a!=b).any(2);above[counts['collar_row']:]=False
        protected=above&(face(a)|face(b))
        assert above.sum()==counts['changed_above_collar'] and protected.sum()==counts['changed_in_face']
        mask=above.astype('uint8')*128;mask[protected]=255
        cv2.imwrite(str(folder/(name+'.png')),mask)
        y,x=np.nonzero(protected)
        audit[name]=dict(above=int(above.sum()),protected=int(protected.sum()),protected_xy=np.stack([x,y],1).tolist())
    Path(f'{tag}_face_pixels.json').write_text(json.dumps(audit,separators=(',',':'))+'\n')
