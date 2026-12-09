import sys,numpy as np,cv2
import sculpt_g as S, metrics
from scipy import ndimage
spec=sys.argv[1]; out=sys.argv[2]
p={**S.DEFAULT,'uvremap':0,**{s.split('=')[0]:float(s.split('=')[1]) for s in spec.split()}}
h,src,_=S.make(p); tiles=[]
for v in ['head_profile_l','head_profile_r']:
    m=metrics.prot(h['V'],h['F'],v)['mask']; sh=metrics._cache[v]
    pr=m&~sh; lab,n=ndimage.label(pr); s=ndimage.sum(pr,lab,range(1,n+1)); big=lab==(np.argmax(s)+1)
    im=np.full(m.shape+(3,),220,np.uint8); im[sh]=(180,180,180); im[m]=(90,90,90); im[pr]=(0,140,255); im[big]=(0,0,220)
    tiles.append(im[150:700,100:1000])
cv2.imwrite(out,np.vstack(tiles))
