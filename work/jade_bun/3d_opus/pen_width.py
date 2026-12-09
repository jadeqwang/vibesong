"""Pencil shaft width (yellow body) in px, measured perpendicular to each pencil's line at several points along the visible upper shaft.
v5: hand-read pieces (v5/pencils.json, OWN mapping). 3D: projected cap->tip from a pens json.
usage: pen_width.py RENDER_DIR PENS.json [label]  -> prints per view pink/blue median width (px) for v5 and 3D"""
import sys, json; sys.path.insert(0,'.'); from lib3d import *
from pencil_fit import OWN
P=json.load(open(ROOT+'/work/jade_bun/v5/pencils.json'))
def yellow(im):
    hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); h,s,v=hsv[...,0].astype(int),hsv[...,1].astype(int),hsv[...,2].astype(int)
    return (h>=14)&(h<=32)&(s>110)&(v>120)
def widths(im,p0,p1,frac=None,span=None):
    # run length of yellow across the line, sampled every 3 px from the cap over `span` px; returns the widths > 4 px
    m=yellow(im); p0=np.array(p0,float); p1=np.array(p1,float); d=(p1-p0)/np.linalg.norm(p1-p0); n=np.array([-d[1],d[0]]); out=[]
    for s_ in np.arange(0,span or np.linalg.norm(p1-p0),3):
        c=p0+s_*d; cnt=0
        for t in np.arange(-25,25.5,.5):
            q=c+t*n; x,y=int(round(q[0])),int(round(q[1]))
            if 0<=x<im.shape[1] and 0<=y<im.shape[0] and m[y,x]: cnt+=1
        if cnt*.5>4: out.append(cnt*.5)
    return out
def _old(im,p0,p1,frac=(0.12,0.2,0.28,0.36)):
    m=yellow(im); p0=np.array(p0,float); p1=np.array(p1,float); d=(p1-p0)/np.linalg.norm(p1-p0); n=np.array([-d[1],d[0]]); out=[]
    for f in frac:
        c=p0+f*(p1-p0)
        best=0
        for off in np.arange(-12,13,2):   # small search along the normal for the shaft centre (hand-read lines are approximate)
            run=0;cnt=0
            for t in np.arange(-40,40.5,.5):
                q=c+(t+off*0)*n; x,y=int(round(q[0])),int(round(q[1]))
                if 0<=x<im.shape[1] and 0<=y<im.shape[0] and m[y,x]: cnt+=1
            best=max(best,cnt*.5); break
        out.append(best)
    return out
if __name__=='__main__':
    rd,pj=sys.argv[1:3]; PF=json.load(open(pj)); res={}
    for v in VIEWS:
        c=cams.cam(v); a=cv2.imread(f'{V5}/{v}.png'); b=cv2.imread(f'{rd}/{v}.png'); r={}
        for col in ('pink','blue'):
            x0,y0,x1,y1=P[v[5:]][OWN[v[5:]][col][0]]
            # v5 piece: extend to full pencil length estimate using the piece direction (only upper shaft sampled)
            wv=widths(a,(x0,y0),(x1,y1))
            cap=c.project(np.array(PF[col]['cap']))[0][0]; tip=c.project(np.array(PF[col]['tip']))[0][0]
            L2=np.linalg.norm([x1-x0,y1-y0]); L3=np.linalg.norm(tip-cap)
            # sample the 3D shaft over the same absolute distances from the cap as the v5 samples
            w3=widths(b,cap,tip,span=min(L2,L3))
            q=lambda w:float(np.percentile(w,75)) if len(w)>2 else 0.
            r[col]=dict(v5=q(wv),d3=q(w3),n_v5=len(wv),n_3d=len(w3))
        res[v]=r; print(v,{k:(r[k]['v5'],r[k]['d3']) for k in r})
    json.dump(res,open(f'{rd}/penwidth.json','w'),indent=1)
