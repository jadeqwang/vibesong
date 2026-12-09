import sys; sys.path.insert(0,'.'); from lib3d import *
from scipy import ndimage
g=GLB(CORE); BV,BF=load_mesh(g,'Body'); keep=BV[BF][:,:,1].min(1)>1.25
out=sys.argv[1]; hps=sys.argv[2:]
rows=[]
for hp in hps:
    h=np.load(hp); tl=[]
    for v in ['head_front','head_high_front','head_q34_l','head_q34_r','head_profile_l','head_profile_r','head_back']:
        L=LM[v]; a=cv2.imread(f'{V5}/{v}.png'); lum=a.astype(float)@[.11,.59,.3]
        m=ndimage.binary_opening(lum<70,iterations=3); m[L['chin']:]=0; lab,n=ndimage.label(m); s=ndimage.sum(m,lab,range(1,n+1)); m=ndimage.binary_fill_holes(ndimage.binary_closing(lab==np.argmax(s)+1,iterations=4))
        lab3=raster([(BV,BF[keep],1),(h['V'],h['F'],2)],v); hm=lab3==2; sk=lab3==1
        im=np.full(m.shape+(3,),230,np.uint8); im[sk]=(200,215,235)
        im[m&~hm]=(40,40,230); im[hm&~m]=(40,180,40); im[hm&m]=(30,30,30)
        tl.append(cv2.resize(im[60:900,100:924],(330,336)))
    rows.append(np.hstack(tl))
cv2.imwrite(out,np.vstack(rows))
