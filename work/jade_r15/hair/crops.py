import cv2,numpy as np,sys
t=sys.argv[1]; d=f'out/{t}_r/'; R='/home/jade/Documents/vibesong/assets/concepts/jade_turn_r2/'
c=lambda D,v,x,y,w=420:cv2.resize(cv2.imread(D+v+'.png')[y:y+w,x:x+w],(600,600))
L=[('head_profile_l',330,260),('head_profile_r',270,260),('head_front',300,60),('head_q34_r',200,120),('head_q34_l',400,120)]
cv2.imwrite(f'out/{t}_crops.jpg',np.vstack([np.hstack([c(D,*a) for a in L]) for D in (R,d)]),[cv2.IMWRITE_JPEG_QUALITY,88])
