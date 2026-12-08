"""Hands at 3x: drawing | renders. usage handcrop.py out.jpg dir..."""
import sys,os,cv2,numpy as np
A='/home/jade/Documents/vibesong/work/jade_r15/tmp/astra_body'
out=os.path.abspath(sys.argv[1]);rds=[os.path.abspath(r) for r in sys.argv[2:]]
os.chdir(A);sys.path.insert(0,A);sys.path.insert(0,A+'/tools')
import comparison as C
box={'front':[(480,600,10,110),(480,600,338,438)],'q34':[(480,600,30,130),(480,600,320,420)],'profile':[(470,590,150,250)],'back':[(480,600,10,110),(480,600,338,438)]}
rows=[]
for v,bs in box.items():
  for (y0,y1,x0,x1) in bs:
    cells=[C.drawing(v)[0][y0:y1,x0:x1]]+[C.render(r,v)[y0:y1,x0:x1] for r in rds]
    cells=[cv2.resize(c,None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC) for c in cells]
    row=np.hstack([np.pad(c,((0,0),(0,6),(0,0)),constant_values=255) for c in cells]);cv2.putText(row,v,(5,20),0,.6,(0,0,200),2);rows.append(row)
cv2.imwrite(out,np.vstack([np.pad(r,((0,6),(0,0),(0,0)),constant_values=255) for r in rows]),[cv2.IMWRITE_JPEG_QUALITY,88])
