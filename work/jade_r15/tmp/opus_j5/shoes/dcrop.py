import sys,os,cv2,numpy as np
A='/home/jade/Documents/vibesong/work/jade_r15/tmp/astra_body'
os.chdir(A);sys.path.insert(0,A);sys.path.insert(0,A+'/tools')
import comparison as C
out=sys.argv[1];rds=sys.argv[2:]
rows=[]
for v in C.views:
  cells=[C.drawing(v)[0][880:1024]]+[C.render(rd,v)[880:1024] for rd in rds]
  rows.append(np.hstack([np.pad(c,((0,4),(0,4),(0,0)),constant_values=255) for c in cells]))
im=np.vstack(rows); im=cv2.resize(im,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
cv2.imwrite(out,im)
