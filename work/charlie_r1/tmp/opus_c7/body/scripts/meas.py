"""Boot/hem measures on Godot ID renders: drawing / ac4z / tags. usage: meas.py out.json tag:dir ..."""
import sys,json,cv2,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from ac_measure import masks
A4=Path(__file__).resolve().parents[3]/'astra_c4'
sys.path.insert(0,str(A4/'shoes'))
from shoe_measure import sole_edge,width_band,steps
def blobs(b):
    n,l,s,_=cv2.connectedComponentsWithStats(b.astype('uint8'),8)
    return sorted([l==k for k in range(1,n) if s[k,4]>300],key=lambda m:np.where(m)[1].mean())
def tilt(m):
    ys,xs=np.where(m);bot=ys.max();k=ys>bot-14
    P=np.c_[xs[k],ys[k]].astype(float);P-=P.mean(0);w,v=np.linalg.eigh(P.T@P);a=v[:,1]
    if a[0]<0:a=-a
    return round(float(np.degrees(np.arctan2(a[1],a[0]))),1)
def toecap(m,i):
    ys,xs=np.where(m)
    tip=xs.min();col=tip+14
    c=np.flatnonzero(m[:,col]);return int(c.max()-c.min()+1)
def hemrow(C):
    row=np.where(C[460]==2)[0];center=(row[0]+row[-1])/2;w=np.ptp(row)
    cols=range(int(center-.2*w),int(center+.2*w)+1)
    return float(np.median([np.flatnonzero(C[:,x]==2).max() for x in cols if np.any(C[:,x]==2)]))
def one(i,C,ref):
    b=C==4;b[:840]=0;d=ref==4;d[:840]=0
    cu,ta=sole_edge(b),sole_edge(d);hit=(cu>=0)&(ta>=0)
    r=dict(area=int(b.sum()),iou=round(float((b&d).sum()/(b|d).sum()),3),sole_mae=round(float(abs(cu[hit]-ta[hit]).mean()),2),
           top=int(np.where(b.any(1))[0].min()),hem=hemrow(C))
    bl=blobs(b)
    r['widths']=[int(np.ptp(np.where(m)[1])+1) for m in bl]
    if i in (0,1):r['sole_tilt']=[tilt(m) for m in bl]
    if i==0:r['heel_rows']=width_band(b,0)
    if i in (1,2):r['toecap_h']=[toecap(m,i) for m in bl]
    if i==3:r['heel_step']=steps(b)
    return r
out={}
for i,v in enumerate(['front','q34','profile','back']):
    ref=masks(i);out[v]={'drawing':one(i,ref.copy(),ref)}
    for a in sys.argv[2:]:
        t,dd=a.split(':');out[v][t]=one(i,masks(i,dd),ref)
Path(sys.argv[1]).write_text(json.dumps(out,indent=1))
for v in out:
    print(v)
    for t in out[v]:print('  ',t,out[v][t])
