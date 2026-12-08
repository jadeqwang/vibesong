import sys,os,cv2,numpy as np
A='/home/jade/Documents/vibesong/work/jade_r15/tmp/astra_body';rds=[os.path.abspath(r) for r in sys.argv[1:]]
os.chdir(A);sys.path.insert(0,A);sys.path.insert(0,A+'/tools');import comparison as C
for v,b in [('front',(700,850,150,200)),('profile',(700,840,190,240)),('back',(700,850,150,200))]:
  y0,y1,x0,x1=b;o=[]
  for im in [C.drawing(v)[0]]+[C.render(r,v) for r in rds]:
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(float);hf=g-cv2.GaussianBlur(g,(0,0),2.0)
    o.append(round(float(hf[y0:y1,x0:x1].std()),2))
  print(v,'hf std (drawing, renders...)',o)
