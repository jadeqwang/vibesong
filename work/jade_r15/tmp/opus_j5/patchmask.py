"""Patch extents from render-vs-no-patch diff (registered px). usage patchmask.py nopatch_dir dir... ; also writes tmp/patch_cmp2.jpg crops."""
import sys,os,cv2,numpy as np
A='/home/jade/Documents/vibesong/work/jade_r15/tmp/astra_body';o=os.getcwd();none_d=os.path.abspath(sys.argv[1]);rds=[os.path.abspath(r) for r in sys.argv[2:]]
os.chdir(A);sys.path.insert(0,A);sys.path.insert(0,A+'/tools')
import comparison as C
DR={'front':(29,46),'q34':(34,48),'profile':(38,48)}  # drawing w,h read off tmp/patch_grid.jpg
rows=[]
for v in DR:
  none=C.render(none_d,v).astype(int);line=[f'{v}: drawing w/h {DR[v]}']
  for r in rds:
    m=np.abs(C.render(r,v).astype(int)-none).max(2)>40;m=cv2.morphologyEx(m.astype('uint8'),cv2.MORPH_CLOSE,np.ones((5,5),'uint8'))
    ys,xs=np.nonzero(m);line.append(f'{os.path.basename(r)} {np.ptp(xs)+1}/{np.ptp(ys)+1}')
  print(' | '.join(line))
  y0,y1,x0,x1={'front':(290,370,300,400),'q34':(290,370,290,390),'profile':(290,370,180,280)}[v]
  cells=[C.drawing(v)[0][y0:y1,x0:x1]]+[C.render(r,v)[y0:y1,x0:x1] for r in rds]
  rows.append(np.hstack([np.pad(cv2.resize(c,None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC),((0,0),(0,6),(0,0)),constant_values=255) for c in cells]))
cv2.imwrite(o+'/tmp/patch_cmp2.jpg',np.vstack(rows))
