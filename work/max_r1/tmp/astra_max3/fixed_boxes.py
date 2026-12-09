"""Repeat the two independent eye boxes established in round two at all native crop scales."""
import json
from pathlib import Path
import cv2,numpy as np
checks={}
for tag in ('am52','am54','am59'):
    for k in (1,2,4):
        for yaw,boxes in [(-16,[(234,151,357,240),(407,151,504,240)]),(0,[(192,146,326,246),(390,149,507,242)])]:
            mode='eyes' if k==1 else 'detail'
            name=f'eye_{yaw}_0.png' if k==1 else f'eye_{yaw}_{k}x.png'
            a=cv2.imread(str(Path('audit')/tag/mode/name));b=cv2.imread(str(Path('../astra_max2/audit/am49')/mode/name))
            diff=np.any(a!=b,2);counts=[]
            for x,y,X,Y in boxes:
                region=diff[k*y:k*Y,k*x:k*X];counts.append(int(region.sum()));region[:]=False
            assert not diff.any(),(tag,k,yaw)
            checks[f'{tag}_{name}']=dict(near_far_pixels=counts,outside_round2_eye_boxes=0)
Path('audit/fixed_eye_boxes.json').write_text(json.dumps(checks,indent=1))
