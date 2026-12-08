from pathlib import Path
import cv2,numpy as np,json
from ab_measure import VIEWS,drawing_mask,read,register,fg,warp,REF,N
from ab2_measure import roof
art=read(REF)
def registered(folder):
 for v,az in VIEWS.items():
  name='body_y+'+az+'.png'
  mask=drawing_mask(art,v);reg=register(art,mask,read(N/'audit/out/xmn20c/body'/name),v)
  im=read(Path(folder)/name)
  yield v,mask,warp(im,*reg,art.shape[:2]),warp(fg(im).astype('uint8'),*reg,art.shape[:2],True)>0,reg
if __name__=='__main__':
 import sys
 rows=[]
 for v,d,im,m,reg in registered(sys.argv[1]):
  x=int(np.mean(np.where(d[282])[0][[0,-1]]));crop=np.s_[200:355,x-145:x+146]
  print(v,x,reg,roof(d,v,d),roof(m,v,d))
  for y in [235,245,255,265,275,290,315]:
   a,b=[np.where(z[y])[0][[0,-1]] for z in [d,m]];print(y,(b-a).tolist(),end=' ')
  print()
  rows.append(np.hstack([art[crop],im[crop]]))
 cv2.imwrite('audit/am_standing_crops.jpg',np.vstack(rows))
