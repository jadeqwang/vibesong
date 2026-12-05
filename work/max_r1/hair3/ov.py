# ov.py view TAG.. : whole-head silhouette disagreement (red drawing-only, blue render-only) per TAG side by side
import sys, cv2, numpy as np; sys.path.insert(0,'/home/jade/Documents/vibesong/work/max_r1/hair3'); from lib import *
sys.path.insert(0,W+'/metric'); from refprep import masks
v=sys.argv[1]; a=cv2.imread(f'{R2}/{v}.png'); A=~masks(a)['bg']; t=[]
for T in sys.argv[2:]:
    b=cv2.imread(f'out/{T}_r/{v}.png'); B=~masks(b)['bg']; o=b.copy(); o[A&~B]=(0,0,255); o[B&~A]=(255,128,0); o[700:]//=2; t.append(o[30:720,150:874])
cv2.imwrite(f'out/ov_{v}.jpg',cv2.resize(np.hstack(t),None,fx=0.5,fy=0.5))
