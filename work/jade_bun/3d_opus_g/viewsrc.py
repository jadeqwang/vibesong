import sys,numpy as np,cv2
from lib3d import raster_col
h=np.load(sys.argv[1]); src=np.load(sys.argv[1].replace('.npz','_src.npy'))
cols=np.array([[40,40,220],[200,200,200],[40,200,40],[220,80,40],[0,220,220],[220,0,220]],float)
F=h['F']; fc=cols[src[F[:,0]]]; tiles=[]
for v in ['head_profile_l','head_front','head_profile_r','head_q34_l']:
    im=raster_col([(h['V'],F,fc)],v); tiles.append(cv2.resize(im[100:760,120:980],(430,330)))
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(tiles[:2]),np.hstack(tiles[2:])]))
