"""armprof.py dir.. : perpendicular arm width profile (10 bins top->fingertip) per arm, views 0,1,3"""
import sys,json,numpy as np
sys.path.insert(0,'.')
from ac_measure import masks
from scipy.ndimage import uniform_filter1d
def spans(row):
    x=np.flatnonzero(row)
    return [(a[0],a[-1]) for a in np.split(x,np.where(np.diff(x)>1)[0]+1) if len(a)>=3] if len(x) else []
def prof(C):
    sk=C==1;cen=np.median(np.where(C[300:450]==2)[1]);res={}
    for side in 'LR':
        rows={}
        for y in range(330,C.shape[0]):
            ss=[s for s in spans(sk[y]) if (s[1]<cen-40 if side=='L' else s[0]>cen+40)]
            if ss:rows[y]=ss[0] if side=='L' else ss[-1]
        ys=np.array(sorted(rows));segs=np.split(ys,np.where(np.diff(ys)>3)[0]+1);ys=max(segs,key=len)
        l=np.array([rows[y][0] for y in ys],float);r=np.array([rows[y][1] for y in ys],float)
        c=uniform_filter1d((l+r)/2,21,mode='nearest');dc=np.gradient(c)
        w=(r-l+1)*np.cos(np.arctan(dc));
        # arc length along axis
        s=np.concatenate([[0],np.cumsum(np.hypot(1,dc[1:]))]);L=s[-1]
        ws=uniform_filter1d(w,7,mode='nearest')
        k=(s>.6*L)&(s<.9*L);iw=np.argmin(np.where(k,ws,1e9))
        bins=[round(float(w[(s>=a*L)&(s<(a+.1)*L)].mean()),1) for a in np.arange(0,1,.1)]
        res[side]=dict(len=round(float(L),1),bins=bins,wrist_s=round(float(s[iw]/L),3),wrist_w=round(float(ws[iw]),1),hand_len=round(float(L-s[iw]),1),
            hand_area=int((r-l+1)[iw:].sum()),arm_area=int((r-l+1)[:iw].sum()),angle=round(float(np.degrees(np.arctan2(c[iw]-c[0],ys[iw]-ys[0]))),1),top=int(ys[0]),tip=int(ys[-1]))
    return res
out={}
for i,v in [(0,'front'),(1,'q34'),(3,'back')]:
    out[v]={'drawing':prof(masks(i))}
    for a in sys.argv[1:]:
        t,d=a.split(':');out[v][t]=prof(masks(i,d))
print(json.dumps(out))
