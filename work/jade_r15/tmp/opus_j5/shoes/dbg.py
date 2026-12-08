import sys,cv2,numpy as np
sys.argv=[sys.argv[0]]+sys.argv[1:]
tags=sys.argv[1:]
exec(open('/home/jade/Documents/vibesong/work/jade_r15/tmp/opus_j5/shoes/measure_shoes.py').read().split("if __name__")[0])
rows=[]
for v in C.views:
    cells=[]
    for t in ['drawing']+tags:
        im,m=get(t,v); shoe,dark,pants,lum=seg(im,m)
        o=im.copy().astype('u1'); o[shoe&~dark]=(o[shoe&~dark]*.5+np.array([0,200,0])*.5).astype('u1'); o[dark]=[0,0,255]; o[pants]=(o[pants]*.5+np.array([255,0,0])*.5).astype('u1')
        cells.append(np.pad(o,((0,4),(0,4),(0,0)),constant_values=255))
    rows.append(np.hstack(cells))
cv2.imwrite(WB+'/tmp/shoes_tmp/dbg.png',np.vstack(rows))
