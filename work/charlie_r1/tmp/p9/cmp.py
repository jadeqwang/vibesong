# tmp/p9/cmp.py A B : LPIPS per view + cells from metric/out/*/scores*.json
import json,sys
def load(t):
    d={}
    for f in ['scores.json','scores_expr.json']:
        try: j=json.load(open(f'metric/out/{t}/{f}'))
        except Exception: continue
        d.update(j if isinstance(j,dict) else {})
    return d
a,b=load(sys.argv[1]),load(sys.argv[2])
for k in sorted(set(a)&set(b)):
    va,vb=a[k],b[k]
    if isinstance(va,dict) and 'lpips' in va: print(k,'lpips',round(va['lpips'],4),round(vb['lpips'],4))
    elif isinstance(va,(int,float)): print(k,va,vb)
