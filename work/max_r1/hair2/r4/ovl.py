# r4/ovl.py RENDERDIR OUT.jpg [views] : drawing vs render hair matte + silhouette overlay, cropped to the head (red = drawing only, blue = render only, white line = drawing sil edge)
import sys, cv2; sys.path.insert(0,'/home/jade/Documents/vibesong/work/max_r1/hair2'); from lib import *
sys.path.insert(0,W+'/metric'); from refprep import masks
from refmask import hairm
D=sys.argv[1]; vs=sys.argv[3].split(',') if len(sys.argv)>3 else ['head_profile_l','head_profile_r','head_front','head_q34_l','head_q34_r','head_back']
tiles=[]
for v in vs:
    a=cv2.imread(f'{R2}/{v}.png'); b=cv2.imread(f'{D}/{v}.png')
    if b is None: continue
    ha=hairm(a); hb=hairm(b); A=~masks(a)['bg']; B=~masks(b)['bg']
    o=(b.astype(np.float32)*0.5+64).astype(np.uint8); o[ha&~hb]=(0,0,255); o[hb&~ha]=(255,128,0)
    e=cv2.Canny(A.astype(np.uint8)*255,50,150)>0; o[e]=(255,255,255); e2=cv2.Canny(B.astype(np.uint8)*255,50,150)>0; o[e2]=(0,255,255)
    cv2.putText(o,v[5:],(20,40),0,1.2,(255,255,255),2)
    tiles.append(cv2.resize(o[0:720,150:870],(480,480)))
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(tiles[i:i+3]) for i in range(0,len(tiles),3)]),[cv2.IMWRITE_JPEG_QUALITY,85])
