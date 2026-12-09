import sys, itertools, json, numpy as np
import sculpt_g as S, metrics, topline
RANGES={'head_profile_l':(400,900),'head_profile_r':(175,700)}
V5T={v:topline.topv5(v) for v in RANGES}
def topmae(V,F,v):
    a=topline.top3d(V,F,v); b=V5T[v]; x0,x1=RANGES[v]; xs=np.arange(x0,x1,5); ok=(a[xs]>0)&(b[xs]>0)
    return round(float(np.mean(np.abs(a[xs][ok]-b[xs][ok]))),1), round(float(np.mean(a[xs][ok]-b[xs][ok])),1)
def score(h):
    r={}
    for v in ['head_front','head_profile_l','head_profile_r']:
        m=metrics.prot(h['V'],h['F'],v); r[v[5:]]=(m['area'],float(m['c']))
    for v in RANGES: r['mae_'+v[-1]]=topmae(h['V'],h['F'],v)
    return r
if __name__=='__main__':
    if sys.argv[1]=='f':
        h=np.load('out/hair_f.npz'); print('f',score(h)); sys.exit()
    base={**S.DEFAULT,'uvremap':0}
    for spec in sys.argv[1:]:
        p={**base,**{s.split('=')[0]:float(s.split('=')[1]) for s in spec.split()}}
        h,_,_=S.make(p); print(spec, score(h), flush=True)
