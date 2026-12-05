# cover.py RENDERDIR.. : approx face-metric 'cover' (metric/score.py) per view: ref face region in the crop vs render face visible (colour segmentation)
import sys, cv2, numpy as np; sys.path.insert(0,'/home/jade/Documents/vibesong/work/max_r1/hair3'); from lib import *
sys.path.insert(0,W+'/metric'); from refprep import masks
FH=387.21
def cover(v,ren):
    ref=cv2.imread(f'{R2}/{v}.png'); mr=masks(ref); mm=masks(ren); H,Wd=ref.shape[:2]
    eye_y,chin_y,brow_y=404,665,330
    if 'profile' not in v:
        lm=W+f'/metric/ref/{v}_mp.npy'
        import os
        if os.path.exists(lm): l=np.load(lm); eye_y=float(l[[33,133,362,263],1].mean()); chin_y=float(l[152,1]); brow_y=float(l[[105,334],1].min())
    M=cv2.erode((mr['face']&mm['face']).astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)
    y0=int(max(0,brow_y-0.14*FH)); y1=int(min(H,chin_y+0.06*FH)); rows=mr['face'][y0:y1]; cx=np.nonzero(rows.any(0))[0]; x0,x1=cx.min(),cx.max()
    s=max(y1-y0,x1-x0); xc=(x0+x1)//2; x0=max(0,xc-s//2); x1=min(Wd,x0+s); y1=min(H,y0+s)
    Mc=M.copy(); Mc[:y0]=0; Mc[y1:]=0; Mc[:,:x0]=0; Mc[:,x1:]=0; refc=mr['face'].copy(); refc[:y0]=0; refc[y1:]=0
    return Mc.sum()/max(1,refc.sum()), (refc&~Mc), (y0,y1,x0,x1)
VS=['head_front','head_q34_l','head_q34_r','head_profile_l','head_profile_r']
for D in sys.argv[1:]:
    out=[]
    for v in VS:
        c,miss,_=cover(v,cv2.imread(f'{D}/{v}.png')); out.append(f'{v[5:]} {c:.3f}')
    print(D.split('/')[-1] or D,' '.join(out))
