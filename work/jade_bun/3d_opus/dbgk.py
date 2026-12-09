import numpy as np, sys; sys.path.insert(0,'.')
from lib3d import *
h=np.load(sys.argv[1]); g=GLB(CORE);BV,BF=load_mesh(g,'Body');BF=BF[BV[BF][:,:,1].min(1)>1.25]
P=np.load(sys.argv[2]); F=h['F']; r=h['region'][F[:,0]]
cols={1:(70,70,80),3:(60,140,60),4:(40,160,200)}; FC=np.array([cols[int(x)] for x in r],float); ims=[]
for v,cr in [('head_back',(150,700,230,800)),('head_profile_l',(150,700,450,1020)),('head_q34_l',(80,630,450,1020))]:
    a=raster_col([(BV,BF,np.tile([150,170,215.],(len(BF),1))),(h['V'],F,FC),(P['V'],P['F'],P['FC'].astype(float))],v); ims.append(a[cr[0]:cr[1],cr[2]:cr[3]])
cv2.imwrite(sys.argv[3],cv2.resize(np.hstack(ims),None,fx=.6,fy=.6))
