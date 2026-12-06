# r6/cmp.py TAG... : per-view lpips/iou/iris/sclera table for tags (neutral + expr)
import json,sys,os
os.chdir('/home/jade/Documents/vibesong/work/max_r1')
tags=sys.argv[1:]
def load(t,f):
    try: return json.load(open(f'metric/out/{t}/{f}'))
    except Exception: return {}
for f in ('scores.json','scores_expr.json'):
    ds=[load(t,f) for t in tags]; views=list(ds[0].keys())
    for v in views:
        row=[]
        for d in ds:
            s=d.get(v)
            if not s: row.append('   -   '); continue
            de=s.get('dE',{})
            row.append(f"{s['lpips']:.3f} i{s['iou']:.3f} ir{de.get('iris') or 0:4.1f} sc{de.get('sclera') or 0:4.1f}")
        print(f"{v:18s}"+' | '.join(row))
