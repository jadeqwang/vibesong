"""m7.py tag:iddir ... : arm/leg/hem/torso measures vs drawing (turnaround px). prints json"""
import sys,json,numpy as np
sys.path.insert(0,'.')
from ac_measure import masks
def spans(row,minlen=3):
    x=np.flatnonzero(row)
    if not len(x):return []
    return [(a[0],a[-1]) for a in np.split(x,np.where(np.diff(x)>1)[0]+1) if len(a)>=minlen]
def arms(C):
    """outermost skin spans per row, left & right, below the sleeve."""
    sk=(C==1);H,W=C.shape;out={}
    tee=np.where((C==2).any(1))[0];cen=np.median(np.where(C[300:450]==2)[1])
    for side,sel in (('L',lambda s:s[0]),('R',lambda s:s[-1])):
        rows={}
        for y in range(250,H):
            ss=[s for s in spans(sk[y]) if (s[1]<cen-40 if side=='L' else s[0]>cen+40)]
            if ss:s=sel(ss);rows[y]=(s[0],s[1])
        if not rows:continue
        ys=np.array(sorted(rows));br=np.where(np.diff(ys)>3)[0]
        segs=np.split(ys,br+1);ys=max(segs,key=len);w=np.array([rows[y][1]-rows[y][0]+1 for y in ys])
        top,bot=ys.min(),ys.max();L=bot-top
        # wrist = min width in lower 45-80% of span
        k=(ys>top+.55*L)&(ys<top+.85*L);wy=ys[k][np.argmin(w[k])]
        def band(a,b):m=(ys>=top+a*L)&(ys<top+b*L);return round(float(np.median(w[m])),1)
        area=lambda a,b:int(w[(ys>=a)&(ys<=b)].sum())
        out[side]=dict(top=int(top),bot=int(bot),upper=band(.05,.25),elbow=band(.3,.4),forearm=band(.42,.55),wrist=int(w[ys==wy][0]),wrist_y=int(wy),
                       hand_len=int(bot-wy),hand_area=area(wy,bot),arm_area=area(top,wy),cx_upper=round(float(np.mean([np.mean(rows[y]) for y in ys if y<top+.25*L])),1),cx_hand=round(float(np.mean([np.mean(rows[y]) for y in ys if y>wy])),1))
    return out
def legs(C):
    J=(C==3);ys=np.where(J.any(1))[0];top,bot=ys.min(),ys.max()
    res={'top':int(top),'bot':int(bot)}
    for f in (.35,.5,.65,.8,.95):
        y=int(top+f*(bot-top));s=spans(J[y],3)
        if len(s)>=2:res[f'r{int(f*100)}']=dict(y=y,outL=int(s[0][0]),inL=int(s[0][1]),inR=int(s[-1][0]),outR=int(s[-1][1]),gap=int(s[-1][0]-s[0][1]-1))
        elif s:res[f'r{int(f*100)}']=dict(y=y,outL=int(s[0][0]),outR=int(s[-1][1]),gap=0)
    # crotch: first row (from top) with two spans
    for y in range(top,bot):
        if len(spans(J[y],3))>=2:res['crotch']=int(y);break
    return res
def tee(C):
    T=(C==2);T[:210]=0
    row=np.where(T[460])[0];c=(row[0]+row[-1])/2;w=np.ptp(row)
    cols=range(int(c-.2*w),int(c+.2*w)+1)
    hem=float(np.median([np.flatnonzero(T[:,x]).max() for x in cols if T[:,x].any()]))
    wid={y:int(np.ptp(np.where(T[y])[0])+1) if T[y].any() else 0 for y in (300,350,400,450)}
    return dict(hem=hem,width=wid,area=int(T.sum()))
def all_(C,i):
    r=dict(tee=tee(C),legs=legs(C))
    if i!=2:r['arms']=arms(C)
    else:
        sk=C==1;sk[:290]=0;r['skin_below_neck']=int(sk.sum())
    return r
out={}
for i,v in enumerate(['front','q34','profile','back']):
    out[v]={'drawing':all_(masks(i),i)}
    for a in sys.argv[1:]:
        t,d=a.split(':');out[v][t]=all_(masks(i,d),i)
print(json.dumps(out,default=int))
