"""1420 patch extents in registered panels: bbox of the white disc bounded by its dark ring. usage patchmeas.py dir..."""
import sys,os,cv2,numpy as np,json
A='/home/jade/Documents/vibesong/work/jade_r15/tmp/astra_body';rds=[os.path.abspath(r) for r in sys.argv[1:]]
os.chdir(A);sys.path.insert(0,A);sys.path.insert(0,A+'/tools')
import comparison as C
seed={'front':(300,390,360,448),'q34':(290,380,330,420),'profile':(290,370,170,280)}
def meas(im,v):
    y0,y1,x0,x1=seed[v];c=im[y0:y1,x0:x1].astype(int)
    dark=(c.max(2)<90).astype('uint8')
    n,l,st,_=cv2.connectedComponentsWithStats(dark)
    # ring = dark component with the largest bbox area that is roughly round
    best=None
    for k in range(1,n):
        x,y,w,h,a=st[k]
        if a<25 or w<8 or h<15:continue
        if best is None or w*h>best[2]*best[3]:best=(x,y,w,h,a)
    if best is None:return None
    x,y,w,h,a=best;ring=(l==[k for k in range(1,n) if tuple(st[k])==best][0])
    # ring thickness ~ area / perimeter
    th=a/(np.pi*(w+h)/2)
    return dict(w=int(w),h=int(h),cx=float(x0+x+w/2),cy=float(y0+y+h/2),ring_px=round(float(th),2))
out={}
for name,src in [('drawing',None)]+[(os.path.basename(r),r) for r in rds]:
    out[name]={v:meas(C.drawing(v)[0] if src is None else C.render(src,v),v) for v in seed}
print(json.dumps(out,indent=0))
