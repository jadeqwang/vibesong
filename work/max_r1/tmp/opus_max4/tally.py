import json,sys
name=sys.argv[1];key=json.load(open(f'audit/{name}_key.json'))
for rid in key:
    try:v=json.load(open(f'audit/{name}_{rid}_verdicts.json'))
    except FileNotFoundError:continue
    t={'new':0,'before':0,'tie':0};ctl=[]
    for fn,k in key[rid].items():
        p=v[fn]['pick'];w='tie' if p=='same' else k[p]
        if k['view']=='repeat':ctl.append(p);continue
        t['tie' if w=='same' else w]+=1;print(rid,fn,k['view'],w,v[fn]['conf'])
    print(rid,t,'controls',ctl)
