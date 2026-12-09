"""Four registered body views. Count hair-tag changes on visible skin above the original collar."""
import sys,json
from pathlib import Path
import cv2
import numpy as np
from scipy.ndimage import binary_fill_holes
from ac_measure import masks
tag,base=sys.argv[1:3]
out={}
for i,n in enumerate(['front','q34','profile','back']):
    a,b=[cv2.imread(f'r_{t}/xcc_body_p{i}.png') for t in [base,tag]]
    top=int(np.where((masks(i,'r_oc02id')==2).any(1))[0][0])
    # Warm skin components incl. ears/neck, below the top of the head/hat. Leave
    # its facial-feature holes filled. Preserve native antialiasing in the RGB diff.
    def skin(im):
        lab=cv2.cvtColor(im[:top],cv2.COLOR_BGR2LAB).astype(int)
        mask=(lab[:,:,1]>137)&(lab[:,:,0]>90)&(lab[:,:,2]>140)
        return binary_fill_holes(mask)
    d=(a[:top]!=b[:top]).any(2)
    m=skin(a)|skin(b)
    out[n]=dict(collar=top,changed=int(d.sum()),changed_on_warm_skin=int((m&d).sum()))
    dest=Path('view')/(tag+'_above_collar')
    dest.mkdir(exist_ok=True,parents=True)
    cv2.imwrite(str(dest/(n+'_turn.png')),np.pad(d,((0,a.shape[0]-top),(0,0))).astype('uint8')*255)
print(json.dumps(out,indent=1))
