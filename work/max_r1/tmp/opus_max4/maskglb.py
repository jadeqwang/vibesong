"""GLB copy whose shirt atlas is a part mask: body red, sleeve green (optionally texture-defined seam)."""
import sys,cv2,numpy as np
from shirtparts import *
src,dst=sys.argv[1:3];sleevemask=sys.argv[3] if len(sys.argv)>3 else None
g,P,F,L=load(src);n=2048
tex=np.zeros((n,n,3),np.uint8);tex[:]=(255,0,0)  # BGR: blue = other (collar, cuffs)
_,Mb=texels(g,F,L,BODY);_,Ms=texels(g,F,L,SLEEVE)
if sleevemask:
    keep=cv2.imread(sleevemask,0)>127;Mb=Mb|(Ms&~keep);Ms=Ms&keep
tex[Mb]=(0,0,255);tex[Ms]=(0,255,0)
im=image_ref(g,'MaxShirt');write(g,im,tex);g.save(dst)
