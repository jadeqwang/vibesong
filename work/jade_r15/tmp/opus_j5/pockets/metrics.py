"""metrics.py OUT.json name=render_dir:chroma_dir ... : silhouette IoU (rows 229+), pocket-row silhouette overshoot vs drawing, edge crispness"""
import sys,os,json,cv2,numpy as np
A='/home/jade/Documents/vibesong/work/jade_r15/tmp/astra_body'
out=os.path.abspath(sys.argv[1]);runs=[(a.split('=')[0],*map(os.path.abspath,a.split('=')[1].split(':'))) for a in sys.argv[2:]]
os.chdir(A);sys.path.insert(0,A);sys.path.insert(0,A+'/tools')
import comparison as C
def ext(r):
  d=np.diff(np.r_[0,r.astype(int),0]);s=np.where(d==1)[0];e=np.where(d==-1)[0]-1
  k=[(a,b) for a,b in zip(s,e) if b-a>14]; return (k[0][0],k[-1][1]) if k else (-1,-1)
BOX={'front':{'thigh':(535,685,100,168),'calf':(738,855,72,142)},'profile':{'thigh':(592,685,148,246),'calf':(735,852,144,250)}}
POCKROWS={'thigh':range(615,676,5),'calf':range(745,786,5)}
def crisp(im,b):
  # cloth-only (navy: B>R+3, eroded 3px so strap/buckle/skin borders are excluded): p97 gradient / p5-p95 contrast
  y0,y1,x0,x1=b;c=im[y0:y1,x0:x1].astype(int);g=cv2.cvtColor(im[y0:y1,x0:x1],cv2.COLOR_BGR2GRAY).astype(float)
  nav=cv2.erode(((c[...,0]>c[...,2]+3)&(c[...,2]<120)).astype('uint8'),np.ones((7,7),'uint8'))>0
  gx=cv2.Sobel(g,cv2.CV_64F,1,0,ksize=3);gy=cv2.Sobel(g,cv2.CV_64F,0,1,ksize=3);m=np.hypot(gx,gy)/8
  lo,hi=np.percentile(g[nav],[5,95]);return round(float(np.percentile(m[nav],97)/(hi-lo)),3)
res={}
for v in C.views:
  dim,dm=C.drawing(v);res.setdefault('drawing',{})[v]={}
  for name,rd,cd in [('drawing',None,None)]+runs:
    im=dim if rd is None else C.render(rd,v);m=dm if cd is None else C.mask(cd,v)
    r=res.setdefault(name,{}).setdefault(v,{})
    r['iou229']=round(float((m[229:]&dm[229:]).sum()/(m[229:]|dm[229:]).sum()),4)
    if v in ('front','back'):
      for pk,rows in POCKROWS.items():
        # outward overshoot of the outer leg edges beyond the drawing's, mean over both sides and rows (px, + = wider)
        o=[];
        for y in rows:
          (dl,dr),(l,rr)=ext(dm[y]),ext(m[y]);o+=[dl-l,rr-dr]
        r[pk+'_overshoot_px']=round(float(np.mean(o)),1)
    if v in BOX:
      for pk,b in BOX[v].items(): r[pk+'_crisp']=crisp(im,b)
json.dump(res,open(out,'w'),indent=1)
for name in res:
  print(name,{v:res[name][v] for v in res[name]})
