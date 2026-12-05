# crops.py TAG REGO out.jpg [TAG2 REGO2 ...]: ref | render(s) nose crops (zoom px 250:770 x, 300:820 y) per view, stacked rows
import sys, cv2, numpy as np
D='/home/jade/Documents/vibesong/work/max_r1/metric/out'; out=sys.argv[-1]; pairs=list(zip(sys.argv[1:-1:2], sys.argv[2:-1:2]))
views=[l for l in (sys.argv and ['head_front','head_q34_l','head_q34_r'])]
import os
if os.environ.get('VIEWS'): views=os.environ['VIEWS'].split(',')
Y0,Y1,X0,X1=[int(x) for x in os.environ.get('BOX','300,820,250,770').split(',')]
rows=[]
for v in views:
    reg=pairs[0][1].split('_')[0] if '_' in pairs[0][1] else pairs[0][1]
    ref=cv2.imread(f'{D}/{pairs[0][0]}/region/{os.environ.get("REFREG",reg)}_{v}_ref.png')
    ims=[ref[Y0:Y1,X0:X1]]+[cv2.imread(f'{D}/{t}/region/{r}_{v}.png')[Y0:Y1,X0:X1] for t,r in pairs]
    rows.append(np.hstack(ims))
cv2.imwrite(out,np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,90])
