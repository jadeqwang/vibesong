# sheet.py RENDERDIR OUTPREFIX : overview (ref over render, silhouette IoUs) + zoom side-by-sides (ref | render)
import sys, cv2; sys.path.insert(0,'/home/jade/Documents/vibesong/work/jade_r15/hair2'); from h2lib import *
sys.path.insert(0,W+'/metric'); from refprep import masks
D,O=sys.argv[1],sys.argv[2]; res={}
def sil(v):
    a=cv2.imread(f'{R2}/{v}.png'); b=cv2.imread(f'{D}/{v}.png'); A=~masks(a)['bg']; B=~masks(b)['bg']
    da=cv2.cvtColor(a,cv2.COLOR_BGR2HSV)[...,2]<70; db=cv2.cvtColor(b,cv2.COLOR_BGR2HSV)[...,2]<70
    top=np.zeros_like(A); top[:700]=True
    iou=lambda x,y:float((x&y).sum()/max(1,(x|y).sum()))
    ov=b.copy(); ov[A&~B&top]=(0,0,255); ov[B&~A&top]=(255,128,0)   # red = reference has head/hair, model empty; blue = model sticks out
    return dict(head=iou(A&top,B&top),dark=iou(da&top,db&top),all=iou(A,B)),ov
rows=[[],[],[]]
for v in V5:
    s,ov=sil(v); res[v]=s; print(f'{v:15s} silhouette IoU head(y<700) {s["head"]:.4f} dark(y<700) {s["dark"]:.4f} whole frame {s["all"]:.4f}')
    rows[0].append(cv2.resize(cv2.imread(f'{R2}/{v}.png'),(512,512),interpolation=cv2.INTER_AREA)); rows[1].append(cv2.resize(cv2.imread(f'{D}/{v}.png'),(512,512),interpolation=cv2.INTER_AREA)); rows[2].append(cv2.resize(ov,(512,512),interpolation=cv2.INTER_AREA))
cv2.imwrite(O+'_over.jpg',np.vstack([np.hstack(r) for r in rows]),[cv2.IMWRITE_JPEG_QUALITY,88]); json.dump(res,open(O+'_sil.json','w'),indent=1)
h=1024//ZOOM//2
for r,(c,vs) in REG.items():
    tiles=[]
    for v in vs:
        p=proj(cam(v),g2b(np.array(c,float))); raw=cv2.imread(f'{R2}/{v}.png')
        M=np.float32([[1,0,h-p[0]],[0,1,h-p[1]]]); crop=cv2.warpAffine(raw,M,(2*h,2*h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        big=cv2.resize(crop,(640,640),interpolation=cv2.INTER_LANCZOS4); ren=cv2.resize(cv2.imread(f'{D}/{r}_{v}.png'),(640,640),interpolation=cv2.INTER_AREA)
        tiles.append(np.vstack([big,ren]))
    cv2.imwrite(f'{O}_{r}.jpg',np.hstack(tiles),[cv2.IMWRITE_JPEG_QUALITY,90])
