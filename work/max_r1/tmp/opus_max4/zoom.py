"""Side-by-side zoom of registered drawing | A | B around a shoulder. usage: zoom.py A B out view x0 y0 w h scale"""
import sys,cv2,numpy as np
from am_standing import registered,art
A,B,out,view=sys.argv[1:5];x0,y0,w,h,s=map(int,sys.argv[5:10])
ra={v:im for v,d,im,m,reg in registered(A)};rb={v:im for v,d,im,m,reg in registered(B)}
c=np.s_[y0:y0+h,x0:x0+w]
img=np.hstack([art[c],np.full((h,2,3),255,np.uint8),ra[view][c],np.full((h,2,3),255,np.uint8),rb[view][c]])
cv2.imwrite(out,cv2.resize(img,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC))
