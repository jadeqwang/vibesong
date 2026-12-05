# pair.py TAG view [y0 y1 x0 x1] : drawing | render crop at full res
import sys, cv2, numpy as np; sys.path.insert(0,'/home/jade/Documents/vibesong/work/max_r1/hair3'); from lib import *
T,v=sys.argv[1:3]; y0,y1,x0,x1=[int(x) for x in sys.argv[3:7]] if len(sys.argv)>3 else (40,720,150,870)
a=cv2.imread(f'{R2}/{v}.png')[y0:y1,x0:x1]; b=cv2.imread(f'out/{T}_r/{v}.png')[y0:y1,x0:x1]
im=np.hstack([a,b]); s=min(1.0,1400/im.shape[1]); cv2.imwrite(f'out/pair_{T}_{v}.jpg',cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA))
