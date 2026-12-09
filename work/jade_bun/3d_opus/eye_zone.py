"""Cache canonical primary iris/sclera masks to keep modeled temple hair clear."""
import sys
sys.argv=['proof_head.py','eye_probe','unused','unused']
from proof_head import M,shots,ref_img,_cm,shot_to_cam,W15,np,cv2
from pathlib import Path
results={}
for sh in shots[:3]:
    v=sh['name']; ref=ref_img(v);mr=_cm(ref)
    ids=M.ids(shot_to_cam(sh),1024)[0]
    lm=np.load(f'{W15}/metric/ref/{v}_mp.npy')
    eye=lm[[33,133,362,263],1].mean();brow=lm[[105,334],1].min();chin=lm[152,1]
    fh=408.34
    m=cv2.erode((mr['face']&np.isin(ids,[1,2,5,6])).astype('uint8'),np.ones((5,5),np.uint8))
    x0,y0,x1,y1=__import__('json').load(open('../3d/proof/bun3d_e/scores.json'))[v]['crop']
    crop=np.zeros_like(m);crop[y0:y1,x0:x1]=m[y0:y1,x0:x1]
    edge=cv2.erode(crop,np.ones((9,9),np.uint8)).astype(bool)
    box=np.zeros_like(edge);box[int(eye-.12*fh):int(eye+.12*fh)]=True
    iris=mr['dark']&edge&box&cv2.dilate(mr['sclera'].astype('uint8'),np.ones((31,31),np.uint8)).astype(bool)
    union=iris|(mr['sclera']&edge&box);results[v]=union
    im=cv2.imread(f'proof/fourth/{v}.png'); a=cv2.imread(f'../3d/proof/bun3d_e/{v}.png')
    diff=union & np.any(im!=a,axis=2); yy,xx=np.nonzero(diff)
    print(v,len(xx),(xx.min(),yy.min(),xx.max(),yy.max()) if len(xx) else None)
    im[union]=(0,255,0);im[diff]=(0,0,255);cv2.imwrite(f'out/eye_{v}.jpg',im[y0:y1,x0:x1])
np.savez('out/eye_zones.npz',**results)
