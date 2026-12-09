"""cmp.py out.png y0 y1 tag... : per view: drawing | tags (beauty) + outline overlay row (green drawing, red tag)"""
import sys,json,cv2,numpy as np
sys.path.insert(0,'.')
from ac_measure import masks
cam=json.load(open('xcc_cam2.json'))
D=cv2.imread('../../../../../assets/concepts/charlie_turn_r1/body_turn.png')
out,y0,y1,tags=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4:]
cols=[]
for i in range(4):
    a,b=cam[i]['crop'];ims=[D[:,a:b]]+[cv2.imread(f'r_{t}/xcc_body_p{i}.png') for t in tags]
    top=np.hstack([cv2.copyMakeBorder(im[y0:y1],0,0,0,3,cv2.BORDER_CONSTANT,value=(255,255,255)) for im in ims])
    dm=(masks(i)>0).astype('uint8');ov=[]
    for t in tags:
        mm=(masks(i,f'r_{t}id')>0).astype('uint8');o=np.full(dm.shape+(3,),235,np.uint8)
        o[(mm>0)&(dm==0)]=(150,150,255);o[(dm>0)&(mm==0)]=(150,255,150);o[(dm>0)&(mm>0)]=(215,215,215)
        for m,c in ((dm,(0,140,0)),(mm,(0,0,220))):
            cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);cv2.drawContours(o,cs,-1,c,1)
        ov.append(cv2.copyMakeBorder(o[y0:y1],0,0,0,3,cv2.BORDER_CONSTANT,value=(255,255,255)))
    bot=np.hstack([np.full((y1-y0,ims[0].shape[1]+3,3),255,np.uint8)]+ov)
    cols.append(cv2.copyMakeBorder(np.vstack([top,bot]),0,0,0,10,cv2.BORDER_CONSTANT,value=(255,255,255)))
cv2.imwrite(out,np.hstack(cols))
