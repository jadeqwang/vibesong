"""Measure the rear outline, the canonical hem row and its visible continuous edge."""
import sys,json,cv2
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'opus_c3'))
from ac_measure import masks
D=Path('torso')
tags=sys.argv[1:] or ['ac41','ac42']
out={}
def bottom(C,x):
    a=np.flatnonzero(C[460:521,x]==2)+460
    for p in np.split(a,np.where(np.diff(a)>1)[0]+1):
        if len(p)>12 and p[0]<=475:return p[-1]
    return -1
for i,nm in enumerate(['front','three-quarter','profile','back']):
    ref=masks(i)
    for t in ['drawing','oc02']+tags:
        if t=='drawing':c=ref
        elif t=='oc02':c=masks(i,'../opus_c3/r_oc02id')
        else:
            ids=D/('r_'+t+'id');ids.mkdir(exist_ok=True)
            for f in (D/('r_'+t)).glob('id_xcc*.png'):
                dest=ids/f.name[3:]
                if not dest.exists():dest.symlink_to(Path('..')/f.parent.name/f.name)
            c=masks(i,ids)
        row=c[460];hi=np.flatnonzero(row==2);center=np.mean([hi.min(),hi.max()]);width=np.ptp(hi)
        hems=[np.flatnonzero(c[:,x]==2).max() for x in range(int(center-.2*width),int(center+.2*width)+1)]
        cols=np.arange(c.shape[1]);cr=np.array([bottom(ref,x) for x in cols]);cc=np.array([bottom(c,x) for x in cols])
        valid=(cr>485)&(cr<513)&(cc>480)
        r={'hem_median':float(np.median(hems)),'hem_edge_mae':round(abs(cr[valid]-cc[valid]).mean(),2),'valid_columns':int(valid.sum())}
        if i==2:
            rows=[400,420,440,460,480,510,520,540,560,580,600,620]
            edge=lambda m,y:np.where(m[y]==(2 if y<490 else 3))[0][-1]
            r['rear_x']={str(y):int(edge(c,y)) for y in rows}
            for cl,ys in [(2,np.arange(405,484)),(3,np.arange(503,623))]:
                r[{2:'tee_rear_mae',3:'jeans_rear_mae'}[cl]]=round(float(np.mean([abs(edge(c,y)-edge(ref,y)) for y in ys])),2)
        out.setdefault(nm,{})[t]=r
print(json.dumps(out,indent=1))
