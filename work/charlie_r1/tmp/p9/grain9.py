# tmp/p9/grain9.py SRC.png DST.png [amp=.02] [s1=3] [s2=8] [seed=9] [clip=2] (Opus cover 9): adds a pixel-scale (at head-shot distance ~3-4 texels = 1 px)
# band of NON-freckle luminance grain on top of the existing texture, same factor on B,G,R, clipped at +-clip std (no dark spots / freckles; canon).
import sys,cv2,numpy as np
src,dst=sys.argv[1:3];o=dict(a.split('=') for a in sys.argv[3:]);g=lambda k,v:float(o.get(k,v))
amp,s1,s2,seed,cl=g('amp',.02),g('s1',3),g('s2',8),int(g('seed',9)),g('clip',2)
t=cv2.imread(src).astype(np.float32);H,W=t.shape[:2]
n=np.random.default_rng(seed).standard_normal((H,W)).astype(np.float32);b=cv2.GaussianBlur(n,(0,0),s1)-cv2.GaussianBlur(n,(0,0),s2);b=np.clip(b/b.std(),-cl,cl)
cv2.imwrite(dst,(t*(1+amp*b)[...,None]).clip(0,255).astype(np.uint8));print('GRAIN9',o)
