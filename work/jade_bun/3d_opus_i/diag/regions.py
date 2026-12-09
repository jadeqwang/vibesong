import sys; sys.path.insert(0,'.'); from lib3d import *
import numpy as np, cv2
hp=sys.argv[1]; out=sys.argv[2]
h=np.load(hp); g=GLB(CORE); BV,BF=load_mesh(g,'Body'); BF=BF[BV[BF][:,:,1].min(1)>1.25]
cols={1:(60,60,200),3:(60,200,60),4:(200,80,60),2:(200,200,60),0:(200,60,200)}
fc=np.array([cols.get(int(r),(128,128,128)) for r in h['region'][h['F'][:,0]]],float)
tiles=[]
for v in ['head_profile_l','head_profile_r','head_q34_l','head_front','head_back']:
    im=raster_col([(BV,BF,np.tile([150,180,230.],(len(BF),1))),(h['V'],h['F'],fc)],v)
    a=cv2.imread(f'{V5}/{v}.png'); a=cv2.resize(a,(1024,1280))
    tiles.append(np.vstack([cv2.resize(a,(400,500)),cv2.resize(im,(400,500))]))
cv2.imwrite(out,np.hstack(tiles))
