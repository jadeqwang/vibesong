"""Side-by-side registered crops drawing | render(s). usage: crops.py out.jpg rd1 [rd2 ...]"""
import sys,os,cv2,numpy as np
A='/home/jade/Documents/vibesong/work/jade_r15/tmp/astra_body'
os.chdir(A);sys.path.insert(0,A);sys.path.insert(0,A+'/tools')
import comparison as C
regions={'hands':(440,620,0,448),'pockets':(560,820,0,448),'feet':(880,1024,0,448),'torso':(230,480,60,390)}
out=sys.argv[1];rds=sys.argv[2:];rows=[]
for reg,(y0,y1,x0,x1) in regions.items():
  for v in C.views:
    cells=[C.drawing(v)[0][y0:y1,x0:x1]]+[C.render(rd,v)[y0:y1,x0:x1] for rd in rds]
    row=np.hstack([np.pad(c,((0,0),(0,4),(0,0)),constant_values=255) for c in cells])
    cv2.putText(row,reg+' '+v,(5,18),0,.55,(0,0,200),2)
    rows.append(row)
W=max(r.shape[1] for r in rows)
rows=[np.pad(r,((0,4),(0,W-r.shape[1]),(0,0)),constant_values=255) for r in rows]
cv2.imwrite(out,np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,90])
