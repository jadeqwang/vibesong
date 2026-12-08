"""zoom.py OUT.jpg view y0 y1 x0 x1 scale rd1 [rd2..]: drawing | renders crops, upscaled, with 10px grid ticks"""
import sys,os,cv2,numpy as np
A='/home/jade/Documents/vibesong/work/jade_r15/tmp/astra_body'
out=os.path.abspath(sys.argv[1]);v=sys.argv[2];y0,y1,x0,x1=map(int,sys.argv[3:7]);sc=float(sys.argv[7]);rds=[os.path.abspath(r) for r in sys.argv[8:]]
os.chdir(A);sys.path.insert(0,A);sys.path.insert(0,A+'/tools')
import comparison as C
cells=[C.drawing(v)[0]]+[C.render(rd,v) for rd in rds];o=[]
for c in cells:
  c=cv2.resize(c[y0:y1,x0:x1],None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC)
  for y in range((y0//10+1)*10,y1,10): cv2.line(c,(0,int((y-y0)*sc)),(8 if y%50 else 20,int((y-y0)*sc)),(0,0,255),1)
  for x in range((x0//10+1)*10,x1,10): cv2.line(c,(int((x-x0)*sc),0),(int((x-x0)*sc),8 if x%50 else 20),(0,0,255),1)
  o.append(np.pad(c,((0,0),(0,4),(0,0)),constant_values=255))
cv2.imwrite(out,np.hstack(o),[cv2.IMWRITE_JPEG_QUALITY,92])
