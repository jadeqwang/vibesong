# sheet.py RENDERDIR OUTPREFIX : whole-head silhouette IoU vs the drawing per view + overview sheet (ref / render / diff) + zoom side-by-sides
import sys, cv2; sys.path.insert(0,'/home/jade/Documents/vibesong/work/jade_r15/hair3'); from lib import *
sys.path.insert(0,W+'/metric'); from refprep import masks
from mkshots import REG, ZOOM
D,O=sys.argv[1],sys.argv[2]; res={}
def hairm(im): 
    V=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)[...,2]; h=(V<92).astype(np.uint8); n,lab,st,_=cv2.connectedComponentsWithStats(h,connectivity=8)
    return lab==(1+np.argmax(st[1:,4])) if n>1 else h.astype(bool)
def sil(v):
    a=cv2.imread(f'{R2}/{v}.png'); b=cv2.imread(f'{D}/{v}.png'); A=~masks(a)['bg']; B=~masks(b)['bg']
    top=np.zeros_like(A); top[:700]=True; ha=hairm(a); hb=hairm(b)
    iou=lambda x,y:float((x&y).sum()/max(1,(x|y).sum()))
    ov=b.copy(); ov[A&~B&top]=(0,0,255); ov[B&~A&top]=(255,128,0)
    hv=b.copy()//2+64; hv[ha&~hb&top]=(0,0,255); hv[hb&~ha&top]=(255,128,0)   # red: drawing has hair, model none; blue: model hair where the drawing has none
    return dict(head=iou(A&top,B&top),hair=iou(ha&top,hb&top),all=iou(A,B)),ov,hv
rows=[[],[],[],[]]; R=lambda x:cv2.resize(x,(448,448),interpolation=cv2.INTER_AREA)
for v in V7:
    s,ov,hv=sil(v); res[v]=s; print(f'{v:15s} IoU head(y<700) {s["head"]:.4f}  hair mask {s["hair"]:.4f}  whole frame {s["all"]:.4f}')
    rows[0].append(R(cv2.imread(f'{R2}/{v}.png'))); rows[1].append(R(cv2.imread(f'{D}/{v}.png'))); rows[2].append(R(ov)); rows[3].append(R(hv))
cv2.imwrite(O+'_over.jpg',np.vstack([np.hstack(r) for r in rows]),[cv2.IMWRITE_JPEG_QUALITY,88]); json.dump(res,open(O+'_sil.json','w'),indent=1)
h=1024//ZOOM//2
for r,(c,vs) in REG.items():
    tiles=[]
    for v in vs:
        p=proj(cam(v),g2b(np.array(c,float))); raw=cv2.imread(f'{R2}/{v}.png')
        Mx=np.float32([[1,0,h-p[0]],[0,1,h-p[1]]]); crop=cv2.warpAffine(raw,Mx,(2*h,2*h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        big=cv2.resize(crop,(640,640),interpolation=cv2.INTER_LANCZOS4); ren=cv2.resize(cv2.imread(f'{D}/{r}_{v}.png'),(640,640),interpolation=cv2.INTER_AREA)
        cv2.imwrite(f'{O}_z_{r}_{v}_ref.png',big); cv2.imwrite(f'{O}_z_{r}_{v}_ren.png',ren)
        tiles.append(np.vstack([big,ren]))
    cv2.imwrite(f'{O}_{r}.jpg',np.hstack(tiles),[cv2.IMWRITE_JPEG_QUALITY,90])
