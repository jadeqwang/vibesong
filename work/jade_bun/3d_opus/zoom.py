import sys; sys.path.insert(0,'.'); from lib3d import *
h=np.load(sys.argv[1]); g=GLB(CORE);BV,BF=load_mesh(g,'Body');BF=BF[BV[BF][:,:,1].min(1)>1.25]
r=h['region'][h['F'][:,0]]; cols={1:(70,70,80),2:(0,0,255),3:(60,140,60),4:(40,160,200)}
FC=np.array([cols[int(x)] for x in r],float); ims=[]
for v,cr in [('head_profile_l',(100,800,400,1020)),('head_back',(100,800,200,820)),('head_q34_r',(60,760,0,620)),('head_q34_l',(60,760,400,1020))]:
    a=raster_col([(BV,BF,np.tile([150,170,215.],(len(BF),1))),(h['V'],h['F'],FC)],v); ims.append(a[cr[0]:cr[1],cr[2]:cr[3]])
cv2.imwrite(sys.argv[2],cv2.resize(np.hstack(ims),None,fx=.6,fy=.6))
