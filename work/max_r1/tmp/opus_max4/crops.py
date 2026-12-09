"""Registered drawing | model torso crops for standing views (2x)."""
import sys,cv2,numpy as np
from am_standing import registered
folder,out=sys.argv[1],sys.argv[2]
from am_standing import art
rows=[]
for v,d,im,m,reg in registered(folder):
    x=int(np.mean(np.where(d[282])[0][[0,-1]]));crop=np.s_[190:420,x-150:x+150]
    rows.append(np.hstack([art[crop],np.full((230,6,3),255,np.uint8),im[crop]]))
img=np.vstack(rows);img=cv2.resize(img,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
cv2.imwrite(out,img)
