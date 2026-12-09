"""Retain all c5 head measures and add image-space extents and rim angles for every view."""
import json
import sys
from pathlib import Path
import cv2
import numpy as np
from scipy.ndimage import gaussian_filter1d
from oc5_headmeas import D, cam, masks, classify, run

tags=sys.argv[1:]
res=run(tags)
for i,view in enumerate(res):
    for tag,r in res[view].items():
        a,b=cam[i]['crop']
        ref = tag == 'drawing'
        img = D[:,a:b] if ref else cv2.imread(f'r_{tag}/xcc_body_p{i}.png')
        seg = masks(i) if ref else masks(i,f'r_{tag}id')
        cap,hair,_,_,collar=classify(img,seg)
        hy,hx=np.nonzero(hair)
        r['hair_width']=int(hx.max()-hx.min()+1)
        r['cap_hair_right_x']=int(np.nonzero(cap|hair)[1].max())
        ys,xs=np.nonzero(cap);left,right=xs.min(),xs.max()
        ratio=(.35,.95) if i in (1,2) else (.1,.9)
        cols=np.arange(left+1,right)
        cols=cols[(cols>left+ratio[0]*(right-left))&(cols<left+ratio[1]*(right-left))]
        cols=cols[cap[:,cols].any(0)]
        lows=[np.flatnonzero(cap[:,x])[-1] for x in cols]
        r['projected_rim_angle_deg']=round(float(np.degrees(np.arctan(np.polyfit(cols,lows,1)[0]))),1)
        # In oblique views measure only where upper hair overhangs the neck.
        # The frontal nape is occluded. Report no anatomical nape gap there.
        if i in (1,2):
            cols=range(199,205) if i==1 else range(144,151)
            tips=[np.flatnonzero(hair[:,x])[-1] for x in cols if hair[:,x].any()]
            r['oblique_hair_to_collar_rows']=round(float(collar-np.mean(tips)),1)
        if i in (0,1):
            # Measure the chin-shadow to tee span across a five-column band.
            x,start,end=[(203,201,220),(159,204,221)][i]
            luma=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)[:,x-2:x+3].mean(1)
            grad=np.gradient(gaussian_filter1d(luma,1.))
            jaw=start+np.argmin(grad[start:end])
            tee=np.median([np.flatnonzero((seg[:,k]==2)&(np.arange(len(seg))>224))[0] for k in range(x-2,x+3)])
            r['visible_neck_rows']=float(tee-jaw)
        else:
            r['visible_neck_rows']=r['bare_neck_rows'] if i==3 else r['oblique_hair_to_collar_rows']
        if ref:
            r.update(outline_iou=1.,caphair_iou=1.)
Path('measures.json').write_text(json.dumps(res,indent=1)+'\n')
