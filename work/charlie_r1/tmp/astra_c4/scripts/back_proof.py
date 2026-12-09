"""Back portrait skin proof, including the exposed ears and neck on both sides of the curls."""
import json,sys
from pathlib import Path
import cv2
import numpy as np
from scipy.ndimage import binary_fill_holes
from uv_guard import face
tag=sys.argv[1]
a,b=[cv2.imread(f'tmp/rear_{t}/head_back.png') for t in ['oc02',tag]]
d=np.any(a!=b,axis=2)
def skin(im):
    lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(int)
    return binary_fill_holes((lab[:,:,1]>137)&(lab[:,:,0]>90)&(lab[:,:,2]>140))
skin_mask=skin(a)|skin(b)
print(json.dumps(dict(all_changed=int(d.sum()),changed_on_warm_skin=int((d&skin_mask).sum()),skin_px=int(skin_mask.sum()))))
