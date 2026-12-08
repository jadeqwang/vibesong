"""oc boots tag (texture only): lift the sole/welt atlas strips (right half of XCC_Boots, bands 3-5 of 6) toward the drawing's
lighter grey-brown outsole. usage: oc_sole.py SRC OUT GAIN_B GAIN_G GAIN_R [BAND4_GAIN]"""
import sys;sys.path.insert(0,'.')
import numpy as np,cv2
from male.xcc_glb import GLB
from ac_fabric import image_for,put_image
src,out=sys.argv[1:3];g=np.array(list(map(float,sys.argv[3:6])));g4=float(sys.argv[6]) if len(sys.argv)>6 else None
b=GLB(src);t=image_for(b,'XCC_Boots').astype(float);H,W=t.shape[:2];W2=W//2;ex=t[:,W2:]
for band in (3,4,5):
    lo=band*W2//6;hi=(band+1)*W2//6;ex[:,lo:hi]*=(g if (band!=4 or g4 is None) else g4)
t[:,W2:]=ex;put_image(b,'XCC_Boots',np.clip(t+.5,0,255).astype('uint8'));b.save(out)
print('bands',[ex[:,b_*W2//6:(b_+1)*W2//6].reshape(-1,3).mean(0).round() for b_ in range(6)])
