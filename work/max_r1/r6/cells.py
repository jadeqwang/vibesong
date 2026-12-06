# r6/cells.py TAG... : primary cells passed (front + 3/4 L/R x 13 bar keys) using page/publish.py BAR
import sys,json,importlib.util,os
os.chdir('/home/jade/Documents/vibesong/work/max_r1')
spec=importlib.util.spec_from_file_location('pub','page/publish.py');P=importlib.util.module_from_spec(spec);sys.argv=[sys.argv[0]]+sys.argv[1:];spec.loader.exec_module(P)
for t in sys.argv[1:]:
    d=json.load(open(f'metric/out/{t}/scores.json'));n=0;tot=0;fails=[]
    for v,_,prim in P.VIEWS:
        if not prim: continue
        for k in P.BAR:
            tot+=1;val=P.get(d.get(v),k);ok=P.passes(k,val,P.thr(k,v,True))
            if ok: n+=1
            else: fails.append(f'{v}:{k}={val}')
    print(t,f'{n}/{tot}',fails)
