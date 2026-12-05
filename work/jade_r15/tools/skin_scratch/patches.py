# patches.py TAG OUT.jpg : zoomed plain-skin patches (drawing | render | x6 contrast drawing | x6 contrast render) for cheek + forehead of the 3 primary views
import sys; sys.path.insert(0,'/home/jade/Documents/vibesong/work/jade_r15/tools'); sys.path.insert(0,'/home/jade/Documents/vibesong/work/jade_r15/metric')
import cv2, numpy as np
from tonecheck import *
tag, out = sys.argv[1], sys.argv[2]; rows=[]
for v, ks in (('head_front',('cheek_iL','forehead','nose_tip')),('head_q34_l',('cheek_iR','chin'))):
    ref=ref_clean(v); ren=cv2.imread(f'{W15}/metric/out/{tag}/{v}.png'); lm=np.load(f'{W15}/metric/ref/{v}_mp.npy'); R=regions(v,lm)
    for k in ks:
        cx,cy=int(R[k][0]),int(R[k][1]); h=40
        a=cv2.resize(ref[cy-h:cy+h,cx-h:cx+h],(400,400),interpolation=cv2.INTER_CUBIC); b=cv2.resize(ren[cy-h:cy+h,cx-h:cx+h],(400,400),interpolation=cv2.INTER_CUBIC)
        f=lambda x: np.clip((x.astype(np.float32)-cv2.GaussianBlur(x.astype(np.float32),(0,0),40))*6+128,0,255).astype(np.uint8)
        rows.append(np.hstack([a,b,f(a),f(b)]))
cv2.imwrite(out,np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,93])
