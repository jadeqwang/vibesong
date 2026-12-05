# fitback2.py RENDERDIR : fit the derived back camera by 2D alignment (scale about the image centre + shift) of the rendered back silhouette
# (hair built WITHOUT the back view: hullviews minus head_back, hcback=0) to the back drawing's silhouette, rows y<620 -> out/backcam.json
import sys, cv2, numpy as np; sys.path.insert(0,'/home/jade/Documents/vibesong/work/max_r1/hair3'); from lib import *
sys.path.insert(0,W+'/metric'); from refprep import masks
A=~masks(cv2.imread(f'{R2}/head_back.png'))['bg']; B=~masks(cv2.imread(sys.argv[1]+'/head_back.png'))['bg']; A[620:]=0
best=None
for s in np.linspace(0.9,1.15,26):
  for dx in range(-30,31,3):
    for dy in range(-70,71,3):
      M=np.float32([[s,0,512-512*s+dx],[0,s,512-512*s+dy]]); Bw=cv2.warpAffine(B.astype(np.uint8),M,(1024,1024),flags=cv2.INTER_NEAREST).astype(bool); Bw[620:]=0
      iou=(A&Bw).sum()/(A|Bw).sum()
      if best is None or iou>best[0]: best=(iou,s,dx,dy)
print('best',best)
iou,s,dx,dy=best; c=cam('head_back'); sh=dict(SH['head_back'])
# image scale s (render grows by s) -> ortho / s ; image shift (dx,dy) px -> camera target moves opposite by (dx,dy)*S/1024 along r, -u
S=sh['ortho']; t=np.array(sh['target'])-(dx*c['r']-dy*c['u'])*S/1024/s
sh['ortho']=S/s; sh['target']=[float(x) for x in t]; json.dump(sh,open(HD+'/out/backcam.json','w')); print(sh)
