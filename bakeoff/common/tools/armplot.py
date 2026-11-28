"""armplot.py rig_arm_Left.npz out.png : front (x,z) + side scatter of the arm segmentation."""
import sys, numpy as np
from PIL import Image, ImageDraw
d=np.load(sys.argv[1]); P=d['P']; W=900; Hh=900
im=Image.new('RGB',(W*2,Hh),(255,255,255)); dr=ImageDraw.Draw(im)
k=Hh/1.75
for i,(a,b) in enumerate([(0,2),(1,2)]):
    for key,col in (('none',(200,200,200)),('C',(120,120,255)),('comp',(0,160,0)),('torsoish',(255,140,0)),('isarm',(220,0,0))):
        m=np.ones(len(P),bool) if key=='none' else d[key]
        if key=='isarm': pass
        u=(P[m,a]*k+W/2+i*W).astype(int); v=(Hh-P[m,b]*k).astype(int)
        for uu,vv in zip(u[::1],v[::1]): im.putpixel((min(max(uu,0),2*W-1),min(max(vv,0),Hh-1)),col)
im.save(sys.argv[2])
