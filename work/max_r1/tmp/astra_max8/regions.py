"""Eye windows fixed on the drawings before measuring candidate pixel differences."""
from pathlib import Path
import numpy as np
VIEWS=['front','high_front','q34_l','q34_r','profile_l','profile_r']
def boxes(view):
    lm=np.load(Path(__file__).resolve().parents[2]/'metric/ref'/f'head_{view}_mp.npy')
    boxes=[]
    for i,inds in enumerate(([33,133,159,145,160,144,153,158],[263,362,386,374,385,380,373,387])):
        if (view=='profile_l' and i==0) or (view=='profile_r' and i==1):continue
        x=lm[inds,0];y=lm[inds,1]
        if view.startswith("profile"):
            y=np.r_[y,381,418] if view.endswith("r") else np.r_[y,374,424]
        boxes.append((int(x.min())-18,int(y.min())-14,int(x.max())+19,int(y.max())+15))
    return boxes
def soft_window(shape):
    h,w=shape;y,x=np.ogrid[:h,:w]
    rim=np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y))
    return np.clip((rim-6)/7,0,1)
