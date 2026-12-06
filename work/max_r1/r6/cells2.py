# r6/cells2.py TAG... : passes per view for ALL neutral views (secondary thresholds for non-primary) + expressions (secondary)
import sys,json,importlib.util,os
os.chdir('/home/jade/Documents/vibesong/work/max_r1')
spec=importlib.util.spec_from_file_location('pub','page/publish.py');P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
for t in sys.argv[1:]:
    out=[]
    for f,views in (('scores.json',[(v,p) for v,_,p in P.VIEWS]),('scores_expr.json',[(v,False) for v,_ in P.EXPRS])):
        d=json.load(open(f'metric/out/{t}/{f}'))
        for v,prim in views:
            ok=[P.passes(k,P.get(d.get(v),k),P.thr(k,v,prim)) for k in P.BAR];n=sum(1 for x in ok if x);m=sum(1 for x in ok if x is not None)
            out.append(f'{v.replace("head_","")} {n}/{m}')
    print(t,' | '.join(out))
