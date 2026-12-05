# sheet.py RENDERDIR OUTPREFIX : whole-head silhouette IoU (rows y<700) + hair-matte IoU per view, overview sheet, zoom side-by-sides (ref top, render bottom)
import sys, cv2; sys.path.insert(0,'/home/jade/Documents/vibesong/work/max_r1/hair2'); from lib import *
sys.path.insert(0,W+'/metric'); from refprep import masks
from refmask import hairm
from mkshots import REG, ZOOM
D,O=sys.argv[1],sys.argv[2]; res={}
def sil(v):
    a=cv2.imread(f'{R2}/{v}.png'); b=cv2.imread(f'{D}/{v}.png'); A=~masks(a)['bg']; B=~masks(b)['bg']
    top=np.zeros_like(A); top[:700]=True; ha=hairm(a); hb=hairm(b)
    iou=lambda x,y:float((x&y).sum()/max(1,(x|y).sum()))
    ov=b.copy(); ov[A&~B&top]=(0,0,255); ov[B&~A&top]=(255,128,0)          # red: drawing only, blue: render only
    hv=b.copy()//2+64; hv[ha&~hb&top]=(0,0,255); hv[hb&~ha&top]=(255,128,0)
    t6=np.zeros_like(A); t6[:600]=True
    return dict(head=iou(A&top,B&top),head600=iou(A&t6,B&t6),hair=iou(ha&top,hb&top)),ov,hv
rows=[[],[],[],[]]; R=lambda x:cv2.resize(x[:760],(300,int(300*760/1024)),interpolation=cv2.INTER_AREA)
for v in VALL:
    s,ov,hv=sil(v); res[v]=s; print(f'{v:16s} head IoU(y<700) {s["head"]:.4f}  (y<600) {s["head600"]:.4f}  hair-matte IoU {s["hair"]:.4f}')
    rows[0].append(R(cv2.imread(f'{R2}/{v}.png'))); rows[1].append(R(cv2.imread(f'{D}/{v}.png'))); rows[2].append(R(ov)); rows[3].append(R(hv))
sh=np.vstack([np.hstack(r) for r in rows]); b2=np.full_like(sh[:,:1500],255); b2[:,:sh.shape[1]-1500]=sh[:,1500:]; cv2.imwrite(O+'_over.jpg',np.vstack([sh[:,:1500],b2]),[cv2.IMWRITE_JPEG_QUALITY,85])
json.dump(res,open(O+'_sil.json','w'),indent=1)
h=1024//ZOOM//2
for r,d in REG.items():
    tiles=[]
    for v,c in d.items():
        p=proj(cam(v),np.array(c,float)); raw=cv2.imread(f'{R2}/{v}.png')
        Mx=np.float32([[1,0,h-p[0]],[0,1,h-p[1]]]); crop=cv2.warpAffine(raw,Mx,(2*h,2*h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        big=cv2.resize(crop,(360,360),interpolation=cv2.INTER_CUBIC); ren=cv2.resize(cv2.imread(f'{D}/{r}_{v}.png'),(360,360),interpolation=cv2.INTER_AREA)
        tiles.append(np.vstack([big,ren]))
    cv2.imwrite(f'{O}_{r}.jpg',np.hstack(tiles),[cv2.IMWRITE_JPEG_QUALITY,88])
