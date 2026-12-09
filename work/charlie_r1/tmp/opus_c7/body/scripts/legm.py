import sys,json,numpy as np
sys.path.insert(0,'.')
from ac_measure import masks
def spans(row):
    x=np.flatnonzero(row)
    return [(int(a[0]),int(a[-1])) for a in np.split(x,np.where(np.diff(x)>1)[0]+1) if len(a)>=3] if len(x) else []
def iou(a,b):return round(float((a&b).sum()/max((a|b).sum(),1)),4)
W=lambda m,y:[b-a+1 for a,b in spans(m[y]==3)]
res={}
for i,v in enumerate(['front','q34','profile','back']):
    d=masks(i);res[v]={'drawing':dict(widths={y:W(d,y) for y in (690,740,790,840)},bootA=int((d==4).sum()))}
    for t in sys.argv[1:]:
        m=masks(i,f'r_{t}id');lo=slice(600,None)
        res[v][t]=dict(sil=iou(d[lo]>0,m[lo]>0),jean=iou(d[lo]==3,m[lo]==3),boot=iou(d==4,m==4),bootA=int((m==4).sum()),skin_legs=int((m[600:]==1).sum()),widths={y:W(m,y) for y in (690,740,790,840)})
    for t in res[v]:print(v,t,res[v][t])
json.dump(res,open('view/legm_'+'_'.join(sys.argv[1:])+'.json','w'))
