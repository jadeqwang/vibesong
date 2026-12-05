# fringe_tips.py : spike tips + notches of the drawn fringe in head_front (lowest points of the hair/forehead boundary) -> out/fringe_tips.json + out/fringe_tips.jpg
import sys, cv2, numpy as np; sys.path.insert(0,'/home/jade/Documents/vibesong/work/max_r1/hair2'); from lib import *
from scipy.ndimage import gaussian_filter1d
M=np.load(HD+'/out/refmask.npz'); H=M['head_front_hair']; im=cv2.imread(f'{R2}/head_front.png')
xs=np.arange(330,700); yb=np.full(len(xs),np.nan)
for k,x in enumerate(xs):
    col=H[150:398,x]
    if col.any(): yb[k]=150+np.max(np.nonzero(col)[0])
ok=~np.isnan(yb)&(yb<392); ybs=gaussian_filter1d(np.where(ok,yb,np.nanmax(yb)),1.5)
tips=[];notch=[]
for k in range(4,len(xs)-4):
    if not ok[k]: continue
    w=ybs[max(0,k-12):k+13]
    if ybs[k]==w.max() and ybs[k]-w.min()>8: tips.append((int(xs[k]),float(yb[k])))
    if ybs[k]==w.min() and w.max()-ybs[k]>8: notch.append((int(xs[k]),float(yb[k])))
# drop duplicate tips closer than 10 px
t2=[]
for t in tips:
    if not t2 or t[0]-t2[-1][0]>10: t2.append(t)
json.dump(dict(tips=t2,notches=notch),open(HD+'/out/fringe_tips.json','w'))
for x,y in t2: cv2.circle(im,(x,int(y)),5,(0,0,255),-1)
for x,y in notch: cv2.circle(im,(x,int(y)),4,(255,0,0),-1)
cv2.imwrite(HD+'/out/fringe_tips.jpg',im[100:500,250:780]); print(len(t2),'tips',t2); print('notches',notch)
