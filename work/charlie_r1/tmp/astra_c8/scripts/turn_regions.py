"""Supplemental native-scale face/neck mask audit on the four full figures."""
import json
from pathlib import Path
import cv2,numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import binary_fill_holes
from regions import haircap,runs
def skin(image, ids, collar):
    # Exclude labeled cap/hair before selecting the connected skin component.
    h,c=haircap(ids)
    lab=cv2.cvtColor(image,cv2.COLOR_BGR2LAB).astype(int)
    s=((lab[...,1]>137)&(lab[...,0]>90)&(lab[...,2]>140)&~h&~c).astype('uint8')
    s[collar:]=0
    n,lb,st,_=cv2.connectedComponentsWithStats(s)
    m=(lb==(1+st[1:,4].argmax())).astype('uint8')
    return binary_fill_holes(cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8)))
d=json.load(open('measures.json'));counts={};out=Image.new('RGB',(1000,242),'white')
for i,(view,r) in enumerate(d.items()):
    file=f'xcc_body_p{i}.png'
    a,b=[cv2.imread(str(Path(p)/file)) for p in ['r_oc5u','r_ac8c']]
    a_id,b_id=[cv2.imread(str(Path('tmp')/p/file)) for p in ['oc5u_turnid','ac8_final_turnid']]
    collar=r['oc5u']['collar'];m=skin(a,a_id,collar)|skin(b,b_id,collar)
    ch=m&(a!=b).any(2)
    ha,ca=haircap(a_id);hb,cb=haircap(b_id)
    near=lambda m:cv2.dilate(m.astype('uint8'),np.ones((3,3),np.uint8)).astype(bool)
    h=near(ha|hb);cap=near(ca|cb)
    row={};im=b[:,:,::-1].copy()
    for k,v,col in [('hair_contact',h,(239,155,37)),('cap_only',~h&cap,(248,72,48)),('remaining',~h&~cap,(231,19,73))]:
        mask=ch&v;row[k]=dict(count=int(mask.sum()),runs=runs(mask));im[mask]=col
    counts[view]=row
    x=[120,90,26,111][i];tile=Image.fromarray(im[50:230,x:x+180]).resize((218,218))
    out.paste(tile,(i*250+15,24));ImageDraw.Draw(out).text((i*250+15,3),view,fill='black')
out.save('view/ac8_turn_face_overlay.png')
Path('turn_face_pixels.json').write_text(json.dumps(counts,separators=(',',':'))+'\n')
