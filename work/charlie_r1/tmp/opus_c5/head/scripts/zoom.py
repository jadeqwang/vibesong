"""zoom.py OUT TAG... : head crops (rows 40-250) of drawing + each tag for the 4 views, 3x, with drawing outline (cap|hair) in green."""
import sys,cv2,numpy as np
sys.path.insert(0,'.')
from ac_measure import cam
D=cv2.imread('/home/jade/Documents/vibesong/assets/concepts/charlie_turn_r1/body_turn.png')
out,tags=sys.argv[1],sys.argv[2:]
rows=[]
for i in range(4):
    a,b=cam[i]['crop'];d=D[40:250,a:b]
    cx=(b-a)//2;x0=max(0,cx-110);x1=x0+220
    ims=[d]+[cv2.imread(f'r_{t}/xcc_body_p{i}.png')[40:250] for t in tags]
    bgd=(np.abs(d.astype(int)-d[5,5].astype(int)).max(2)>12).astype('uint8')
    cs,_=cv2.findContours(bgd,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    tiles=[]
    for im in ims:
        im=cv2.resize(np.ascontiguousarray(im[:,x0:x1]),None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC)
        cv2.drawContours(im,[c*3-np.array([x0*3,0]) for c in cs],-1,(0,200,0),1)
        tiles.append(im)
    rows.append(np.hstack(tiles))
cv2.imwrite(out,np.vstack(rows))
