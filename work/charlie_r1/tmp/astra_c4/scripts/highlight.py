"""Increase highlight separation on the UV islands retained by the conservative rear-hair proof."""
import sys
import numpy as np
from ac_fabric import image_for,put_image
from male.xcc_glb import GLB
b=GLB(sys.argv[1]);old=image_for(GLB('build/oc02.glb'),'Charlie_Ringlets').astype(float)
t=image_for(b,'Charlie_Ringlets').astype(float)
lift=(t-old)*float(sys.argv[3])
value=np.clip(old+np.minimum(lift,36),0,255)
put_image(b,'Charlie_Ringlets',np.rint(value).astype('uint8'));b.save(sys.argv[2])
