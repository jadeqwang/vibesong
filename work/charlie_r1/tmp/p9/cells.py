# tmp/p9/cells.py TAG... : primary-view cells passing (publish.py BAR) + failing cells
import json,sys,re
src=open('page/publish.py').read();ns={};exec(src[src.index('BAR = {'):src.index('}\n',src.index('BAR = {'))+2],ns);BAR=ns['BAR']
def get(d,k):
    for p in k.split('.'): d=d.get(p) if isinstance(d,dict) else None
    return d
for t in sys.argv[1:]:
    S=json.load(open(f'metric/out/{t}/scores.json'));ok=n=0;bad=[]
    for v in ['head_front','head_q34_l','head_q34_r']:
        for k,b in BAR.items():
            x=get(S[v],k);th=b[4].get(v,b[3])
            if x is None or x!=x: continue
            n+=1;p=x>=th if b[2]=='>=' else x<=th;ok+=p
            if not p: bad.append((v,k,round(x,4)))
    print(t,f'{ok}/{n}',bad)
