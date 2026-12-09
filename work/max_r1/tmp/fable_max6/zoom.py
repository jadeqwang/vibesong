"""Registered zooms: drawing | om42a | trial, per view, shoulders."""
import sys,cv2,numpy as np
from am_standing import registered,art
tag=sys.argv[1];rows=[]
for (v,d,a,m,_),(_,_,b,_,_) in zip(registered('audit/om42a/basebody'),registered(f'audit/{tag}/basebody')):
    cx=int(np.mean(np.where(d[282])[0][[0,-1]]));box=np.s_[205:375,cx-150:cx+150]
    rows.append(np.hstack([cv2.resize(x[box],None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC) for x in (art,a,b)]))
    cv2.imwrite(f'look/{tag}_{v}.jpg',rows[-1],[cv2.IMWRITE_JPEG_QUALITY,93])
