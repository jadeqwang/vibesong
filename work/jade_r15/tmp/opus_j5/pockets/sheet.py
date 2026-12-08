"""Leg sheet: drawing | render dirs, rows 480-1024 (panel coords), 4 views; optional scale. usage: sheet.py OUT.jpg rd1 [rd2..]"""
import sys,os,cv2,numpy as np
A='/home/jade/Documents/vibesong/work/jade_r15/tmp/astra_body'
WB=os.getcwd();out=os.path.abspath(sys.argv[1]);rds=[os.path.abspath(r) for r in sys.argv[2:]]
os.chdir(A);sys.path.insert(0,A);sys.path.insert(0,A+'/tools')
import comparison as C
cols=[]
for v in C.views:
  cells=[C.drawing(v)[0][480:1024]]+[C.render(rd,v)[480:1024] for rd in rds]
  for c in cells:
    for y in range(500,1024,50): cv2.putText(c,str(y),(0,y-480),0,.35,(0,0,255),1)
  cols.append(np.hstack([np.pad(c,((0,0),(0,3),(0,0)),constant_values=255) for c in cells]))
cv2.imwrite(out,np.vstack(cols[:2]) if False else np.hstack(cols[:2]),[cv2.IMWRITE_JPEG_QUALITY,90])
cv2.imwrite(out.replace('.jpg','_b.jpg'),np.hstack(cols[2:]),[cv2.IMWRITE_JPEG_QUALITY,90])
