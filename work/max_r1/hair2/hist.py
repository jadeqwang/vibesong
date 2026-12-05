# hist.py TAG.. : V percentiles (5/25/50/75/95) of the hair (drawing hair matte & render dark pixels, rows<650) per view, drawing first
import sys, cv2, numpy as np; sys.path.insert(0,'/home/jade/Documents/vibesong/work/max_r1/hair2'); from lib import *
from refmask import hairm
for v in ['head_front','head_q34_r','head_profile_l','head_back']:
    a=cv2.imread(f'{R2}/{v}.png'); m=hairm(a); m[650:]=0; s=f'{v:15s} ref {np.percentile(a.max(2)[m],[5,25,50,75,95]).round().astype(int)}'
    for t in sys.argv[1:]:
        b=cv2.imread(f'{HD}/out/{t}_r/{v}.png'); mb=hairm(b); mb[650:]=0; s+=f' | {t} {np.percentile(b.max(2)[mb],[5,25,50,75,95]).round().astype(int)}'
    print(s)
