"""Finger-gap metric: per hand crop, (convex hull area - skin area)/hull area of the largest skin blob below the cuff. usage handgap.py dir..."""
import sys,os,cv2,numpy as np,json
A='/home/jade/Documents/vibesong/work/jade_r15/tmp/astra_body'
rds=[os.path.abspath(r) for r in sys.argv[1:]]
os.chdir(A);sys.path.insert(0,A);sys.path.insert(0,A+'/tools')
import comparison as C
box={'front':[(480,600,10,110),(480,600,338,438)],'q34':[(480,600,30,130),(480,600,320,420)],'profile':[(470,590,150,250)],'back':[(480,600,10,110),(480,600,338,438)]}
def gap(im):
    im=im.astype(int);b,g,r=im[...,0],im[...,1],im[...,2]
    m=((r>140)&(r-b>35)&(r>g)&(g>b)).astype('uint8')
    n,l,st,_=cv2.connectedComponentsWithStats(m);
    if n<2:return None
    k=1+np.argmax(st[1:,4]);m=(l==k).astype('uint8')
    h=cv2.convexHull(cv2.findNonZero(m));ha=cv2.contourArea(h)
    return round(1-m.sum()/ha,3)
out={}
for name,src in [('drawing',None)]+[(os.path.basename(r),r) for r in rds]:
    out[name]={}
    for v,bs in box.items():
        for i,(y0,y1,x0,x1) in enumerate(bs):
            im=C.drawing(v)[0] if src is None else C.render(src,v)
            out[name][f'{v}{i}']=gap(im[y0:y1,x0:x1])
    vals=[x for x in out[name].values() if x is not None];out[name]['mean']=round(float(np.mean(vals)),3)
print(json.dumps(out))
