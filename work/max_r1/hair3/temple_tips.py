# temple_tips.py : lowest point of the temple hair tongue (in front of the ear) in each profile drawing -> out/temple_tips.json + debug jpg
import sys, cv2, numpy as np; sys.path.insert(0,'/home/jade/Documents/vibesong/work/max_r1/hair3'); from lib import *
M=np.load(HD+'/out/refmask.npz'); out={}; tiles=[]
for v,xr in (('head_profile_l',(470,640)),('head_profile_r',(505,610))):
    H=M[v+'_hair']; im=cv2.imread(f'{R2}/{v}.png'); best=None
    for x in range(*xr):
        col=H[250:480,x]
        if not col.any(): continue
        # first run of hair from the top, its lower end
        ys=np.nonzero(col)[0]; run_end=ys[0]
        for y in ys[1:]:
            if y==run_end+1: run_end=y
            else: break
        y=250+run_end
        if best is None or y>best[1]: best=(x,int(y))
    out[v]=best; cv2.circle(im,best,6,(0,0,255),-1); tiles.append(im[200:600,250:780])
json.dump(out,open(HD+'/out/temple_tips.json','w')); cv2.imwrite(HD+'/out/temple_tips.jpg',np.hstack(tiles)); print(out)
