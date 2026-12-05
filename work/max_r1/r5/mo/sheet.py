# sheet.py OUT.jpg TAG[:RSFX] ... : omouth zoom sheet, first column = drawing
import sys, cv2, numpy as np
W='/home/jade/Documents/vibesong/work/max_r1/metric/out'; vs=['head_front_sing','head_q34_sing','head_front_smile','head_q34_smile']
if len(sys.argv)>2 and sys.argv[2].startswith('reg='): reg=sys.argv[2][4:]; tags=sys.argv[3:]
else: reg='omouth'; tags=sys.argv[2:]
if reg=='mouth': vs=['head_front','head_q34_l','head_q34_r']
rows=[]
for v in vs:
    t0=tags[0].split(':')[0]; im=[cv2.imread(f'{W}/{t0}/region/{reg}_{v}_ref.png')]
    for t in tags:
        tg,_,sf=t.partition(':'); im.append(cv2.imread(f'{W}/{tg}/region/{reg}{sf}_{v}.png'))
    rows.append(np.hstack([cv2.resize(x,(360,360)) for x in im]))
cv2.imwrite(sys.argv[1],np.vstack(rows))
