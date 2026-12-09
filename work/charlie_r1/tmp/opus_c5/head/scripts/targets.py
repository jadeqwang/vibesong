"""Drawing targets per view: outline (non-bg above collar) and cap (classifier cap + adjacent non-hair non-skin band, filled)."""
import sys,cv2,numpy as np
sys.path.insert(0,'.');sys.path.insert(0,'scripts')
from oc5_headmeas import classify
from ac_measure import cam,masks
from scipy.ndimage import binary_fill_holes
D=cv2.imread('/home/jade/Documents/vibesong/assets/concepts/charlie_turn_r1/body_turn.png')
def capfull(img,C):
    cap,hair,out,L,col=classify(img,C)
    lab=cv2.cvtColor(img,cv2.COLOR_BGR2LAB).astype(int);A=lab[...,1]-128;B=lab[...,2]-128
    skin=(A>9)&(L>90)&(B>12)
    near=cv2.dilate(cap.astype('uint8'),np.ones((9,9),np.uint8))>0
    band=near&out&~hair&~skin
    c=binary_fill_holes(cap|band);c[col:]=0
    return c,out,hair,col
def targets(i):
    a,b=cam[i]['crop'];return capfull(D[:,a:b],masks(i))
if __name__=='__main__':
    t=[]
    for i in range(4):
        a,b=cam[i]['crop'];d=D[:,a:b];c,o,h,_=targets(i);v=d.copy();v[c]=v[c]//2+np.array([127,0,0],np.uint8);v[o&~c]=v[o&~c]//2+np.array([0,60,0],np.uint8)
        cx=d.shape[1]//2;t.append(cv2.resize(v[40:250,cx-110:cx+110],None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST))
    cv2.imwrite('view/targets.jpg',np.hstack(t))
