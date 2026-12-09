import sys; sys.path.insert(0,'.'); from lib3d import *
from scipy import ndimage
g=GLB(CORE); BV,BF=load_mesh(g,'Body'); BF=BF[BV[BF][:,:,1].min(1)>1.25]
models={'b':'../3d_astra/out/hair_final.npz','f':'../3d_astra_f/out/hair_f.npz','h':'out/hair_h.npz'}
for a in sys.argv[1:]: k,p=a.split('='); models[k]=p
for v in ['head_profile_l','head_profile_r']:
    c=cams.cam(v); L=LM[v]
    P=np.array([[0,1.6,0],[0,1.6,-.1],[0,1.7,0]]); uv=c.project(P)[0]
    zc=lambda col:(col-uv[0,0])/(uv[1,0]-uv[0,0])*-.1
    yr=lambda row:1.6+(row-uv[0,1])/(uv[2,1]-uv[0,1])*.1
    a=cv2.imread(f'{V5}/{v}.png'); lum=a.astype(float)@[.11,.59,.3]; m=ndimage.binary_opening(lum<70,iterations=3); m[L['chin']:]=0
    lab,n=ndimage.label(m); s=ndimage.sum(m,lab,range(1,n+1)); m=lab==np.argmax(s)+1
    curves={'v5':m}
    skull=raster([(BV,BF,1)],v)>0; curves['skull']=skull
    for k,p in models.items():
        h=np.load(p); curves[k]=raster([(h['V'],h['F'],1)],v)>0
    zs=np.arange(.10,-.20,-.01); cols=[int(round(uv[0,0]+(uv[1,0]-uv[0,0])*z/-.1)) for z in zs]
    print(v, 'z ->', ' '.join(f'{z:6.2f}' for z in zs))
    for k,m in curves.items():
        row=[]
        for col in cols:
            if 0<=col<m.shape[1] and m[:,col].any(): row.append(f'{yr(m[:,col].argmax()):6.3f}')
            else: row.append('   -  ')
        print(f'{k:6s}',' '.join(row))
