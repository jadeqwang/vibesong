"""heads.py OUT.jpg TAG... : per view (profile, back, q34, front) drawing | tags..., head region, same scale (x3)."""
import sys,cv2,numpy as np
sys.path.insert(0,'.')
from ac_measure import cam
D=cv2.imread('/home/jade/Documents/vibesong/assets/concepts/charlie_turn_r1/body_turn.png')
out,tags=sys.argv[1],sys.argv[2:]
Y0,Y1=40,245;rows=[]
for i,nm in [(2,'profile'),(3,'back'),(1,'q34'),(0,'front')]:
    a,b=cam[i]['crop'];d=D[:,a:b];ims=[d]+[cv2.imread(f'r_{t}/xcc_body_p{i}.png') for t in tags]
    W=d.shape[1];c=W//2
    # head x window centred on the cap|hair span of the drawing
    g=(np.abs(d[Y0:Y1].astype(int)-d[5,5].astype(int)).max(2)>12);xs=np.nonzero(g.any(0))[0]
    x0=max(0,(xs.min()+xs.max())//2-110);x1=min(W,x0+220)
    cells=[]
    for k,im in enumerate(ims):
        cr=cv2.resize(im[Y0:Y1,x0:x1],None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC)
        cv2.putText(cr,(['drawing']+tags)[k]+' '+nm,(6,24),cv2.FONT_HERSHEY_SIMPLEX,.7,(0,0,200),2)
        cells.append(np.pad(cr,((0,0),(0,0+6),(0,0)),constant_values=255))
    rows.append(np.hstack(cells))
w=max(r.shape[1] for r in rows);rows=[np.pad(r,((0,6),(0,w-r.shape[1]),(0,0)),constant_values=255) for r in rows]
cv2.imwrite(out,np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,90])
