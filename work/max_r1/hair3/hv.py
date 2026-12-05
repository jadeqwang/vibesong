# hv.py TAG [TAG2] : hair-matte disagreement in profile_l/profile_r/q34_l/front (red = drawing-only hair, blue = render-only hair), crops
import sys, cv2, numpy as np; sys.path.insert(0,'/home/jade/Documents/vibesong/work/max_r1/hair3'); from lib import *
from refmask import hairm
rows=[]
for T in sys.argv[1:]:
    t=[]
    for v in ['head_profile_l','head_profile_r','head_q34_l','head_front']:
        a=cv2.imread(f'{R2}/{v}.png'); b=cv2.imread(f'out/{T}_r/{v}.png'); ha=hairm(a); hb=hairm(b)
        hv=b.copy()//2+64; hv[ha&~hb]=(0,0,255); hv[hb&~ha]=(255,128,0); t.append(cv2.resize(hv[60:720,150:874],(362,330)))
    rows.append(np.hstack(t))
cv2.imwrite(f'out/hv_{sys.argv[-1]}.jpg',np.vstack(rows))
