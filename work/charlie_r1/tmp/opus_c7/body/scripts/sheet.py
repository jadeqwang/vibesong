"""sheet.py out.png tag... : drawing | ac4z | tags boot crops for views 0,1,2,3 (3x)"""
import sys,cv2,numpy as np
from pathlib import Path
H=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(H))
from ac_measure import cam
D=cv2.imread(str(H.parents[3].parent/'assets/concepts/charlie_turn_r1/body_turn.png'))
rows=[]
for i in range(4):
    a,b=cam[i]['crop'];ims=[D[:,a:b]]+[cv2.imread(str(H/f'r_{t}/xcc_body_p{i}.png')) for t in sys.argv[2:]]
    w=ims[0].shape[1];x0,x1=(30,w-30) if i!=2 else (10,w-10)
    rows.append(np.hstack([cv2.copyMakeBorder(im[820:965,x0:x1],0,0,0,4,cv2.BORDER_CONSTANT,value=(255,255,255)) for im in ims]))
W=max(r.shape[1] for r in rows)
s=np.vstack([cv2.copyMakeBorder(r,0,4,0,W-r.shape[1],cv2.BORDER_CONSTANT,value=(255,255,255)) for r in rows])
cv2.imwrite(sys.argv[1],cv2.resize(s,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC))
