"""Where is v5's bun ball in world space? Back-project the profile/back protrusion (measure.py rules) onto the camera plane through x=0."""
import sys; sys.path.insert(0,'.'); from lib3d import *
from scipy import ndimage
g=GLB(CORE); BV,BF=load_mesh(g,'Body'); BF=BF[BV[BF][:,:,1].min(1)>1.25]
h=np.load(sys.argv[1]) if len(sys.argv)>1 else None
def hairmask(im, chin):
    lum = im.astype(float) @ [0.11, 0.59, 0.3]; m = ndimage.binary_opening(lum < 70, iterations=3); m[chin:] = False
    lab, k = ndimage.label(m); s = ndimage.sum(m, lab, range(1, k + 1)); return lab == (np.argmax(s) + 1)
def unproj(c,u,v):
    k=c.res/c.S*c.s; return c.t+np.outer(u-512-c.dx,c.x)/k+np.outer(512+PAD+c.dy-v,c.y)/k
from cams import PAD
for v in ['head_profile_l','head_profile_r','head_back','head_front']:
    c=cams.cam(v); k=c.res/c.S*c.s; L=LM[v]; H=L['chin']-L['top']
    head=raster([(BV,BF,1)],v)>0; shell=cv2.dilate(head.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*int(.033*k)+1,)*2))>0
    a=cv2.imread(f'{V5}/{v}.png'); m=ndimage.binary_fill_holes(ndimage.binary_closing(hairmask(a,L['chin']),iterations=4))
    pr=m&~shell; lab,n=ndimage.label(pr); s=ndimage.sum(pr,lab,range(1,n+1)); big=lab==(np.argmax(s)+1); yy,xx=np.nonzero(big)
    W=unproj(c,xx.astype(float),yy.astype(float))
    print(v,'v5 prot px bbox x',xx.min(),xx.max(),'y',yy.min(),yy.max(),'world centroid',W.mean(0).round(3),'world min',W.min(0).round(3),'max',W.max(0).round(3), 'whole-hair top y', unproj(c,np.array([512.]),np.array([float(np.nonzero(m)[0].min())]))[0].round(3))
