import sys;sys.path.insert(0,'.')
import numpy as np,cv2
from male.xcc_glb import GLB
from ac_fabric import image_for,put_image
b=GLB('build/ac18.glb');t=image_for(b,'XCC_Tee');cv2.imwrite('tmp/ac18_tee_albedo.png',t)
m=t.reshape(-1,3).mean(0);put_image(b,'XCC_Tee',np.broadcast_to(m.astype('uint8'),t.shape).copy());b.save('tmp/diag_teeflat.glb');print(t.shape,m)
