import sys; sys.path.insert(0,'.'); from lib3d import *; import time
g=GLB(CORE); B=load_mesh(g,'Body'); Hr=load_mesh(g,'JadeHair')
for v in ['head_profile_l','head_back','head_q34_l','head_front']:
    t=time.time(); lab=raster([(B[0],B[1],1),(Hr[0],Hr[1],2)],v)
    im=cv2.imread(f'{V5}/{v}.png'); ov=im.copy(); ov[lab==1]=(0.5*ov[lab==1]+[0,0,120]).astype(np.uint8); ov[lab==2]=(0.5*ov[lab==2]+[120,0,0]).astype(np.uint8)
    cv2.imwrite(f'out/tcam_{v}.jpg',cv2.resize(ov,(512,640))); print(v,time.time()-t)
