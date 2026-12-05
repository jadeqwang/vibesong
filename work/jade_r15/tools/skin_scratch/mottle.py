# mottle.py TAG.. : mid-frequency mottle on flat skin patches: L residual after a quadratic surface fit per 72 px patch, std in DoG bands (sigma px)
import sys; sys.path.insert(0,'/home/jade/Documents/vibesong/work/jade_r15/tools'); sys.path.insert(0,'/home/jade/Documents/vibesong/work/jade_r15/metric')
import cv2, numpy as np
from tonecheck import *
from skimage.color import rgb2lab
B=[(0,1),(1,2),(2,4),(4,8)]
def bands(p):
    h,w=p.shape; yy,xx=np.mgrid[0:h,0:w]/h-0.5; Am=np.stack([np.ones_like(xx),xx,yy,xx*xx,yy*yy,xx*yy],-1).reshape(-1,6)
    r=(p.reshape(-1)-Am@np.linalg.lstsq(Am,p.reshape(-1),rcond=None)[0]).reshape(h,w); out=[]
    for a,b in B:
        x=(r if a==0 else cv2.GaussianBlur(r,(0,0),a))-cv2.GaussianBlur(r,(0,0),b); out.append(x[10:-10,10:-10].std())
    return out
def run(tag):
    R_=[];Q_=[];C_=[]
    for v in VIEWS:
        ref=ref_clean(v); ren=cv2.imread(f'{W15}/metric/out/{tag}/{v}.png'); lm=np.load(f'{W15}/metric/ref/{v}_mp.npy'); R=regions(v,lm); val=plain(ref)&plain(ren)
        la=rgb2lab(ref[...,::-1]/255.).astype(np.float32); lb=rgb2lab(ren[...,::-1]/255.).astype(np.float32)
        for k in ('cheek_iL','cheek_iR','forehead','chin'):
            cx,cy=int(R[k][0]),int(R[k][1]); h=36
            if val[cy-h:cy+h,cx-h:cx+h].mean()<0.97: continue
            R_.append(bands(la[cy-h:cy+h,cx-h:cx+h,0])); Q_.append(bands(lb[cy-h:cy+h,cx-h:cx+h,0]))
            C_.append((bands(la[cy-h:cy+h,cx-h:cx+h,1])[2], bands(lb[cy-h:cy+h,cx-h:cx+h,1])[2]))
    f=lambda x:' '.join('%.3f'%y for y in np.mean(x,0))
    print(tag,'bands',B,'drawing L',f(R_),'| render L',f(Q_),'| a* band 2-4: drawing %.3f render %.3f'%tuple(np.mean(C_,0)))
for t in sys.argv[1:]: run(t)
