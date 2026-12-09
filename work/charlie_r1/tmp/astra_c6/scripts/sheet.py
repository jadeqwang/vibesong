"""Original four-camera layout. Each lower pair shows the drawing outline, then the new overlay."""
import sys
import cv2
import numpy as np
from ac_review import cam, masks, root_draw, caption, outline, human, names

tag=sys.argv[1]
upper, lower=[],[]
for i,name in enumerate(names):
    a,b=cam[i]['crop']
    ref=root_draw[:,a:b]
    new=cv2.imread(f'r_{tag}/xcc_body_p{i}.png')
    ref_ids=masks(i)
    new_ids=masks(i,'r_'+tag+'id')
    for is_model,im in [(False,ref),(True,new)]:
        def resize(img):return cv2.resize(img,(round(img.shape[1]*760/1024),760),interpolation=cv2.INTER_AREA)
        upper.append(caption(resize(im),name+'  '+(tag if is_model else 'drawing'),(7,4),16))
        tar=ref_ids>0
        vis=np.full(im.shape,248,np.uint8)
        vis[tar]=(225,230,225)
        if is_model:
            mod=human(new)
            vis[tar&~mod]=(204,232,213)
            vis[mod&~tar]=(205,216,249)
        for mask,cat,color in [(tar,ref_ids,(107,126,45))]+([(mod,new_ids,(76,75,183))] if is_model else []):
            outline(vis,mask,color,2)
            for v in [2,3,4]:outline(vis,cat==v,color,1)
        lower.append(caption(resize(vis),'drawing + '+tag if is_model else 'drawing outline',(7,4),16))
    sep=np.full((760,14,3),255,np.uint8)
    upper.append(sep);lower.append(sep.copy())
u,l=np.hstack(upper),np.hstack(lower)
def line(label,h):
    return caption(np.full((h,u.shape[1],3),255,np.uint8),label,(9,6),20)
cv2.imwrite('ac_jade_sheet.jpg',np.vstack([line('Charlie  /  Drawing and '+tag+' at the four turnaround cameras     |     Held-back groom. Retained build is oc5u.',43),u,line('Outlines at the same scale       Green  /  drawing       Red  /  '+tag,42),l]),[cv2.IMWRITE_JPEG_QUALITY,93])
