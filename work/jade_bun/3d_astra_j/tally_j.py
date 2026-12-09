"""Decode the two blind ballots into j-vs-i / j-vs-b per view."""
import json
key=json.load(open('out/judges/key.json')); out={}; ctrl=[]
for r in ('1','2'):
    votes=json.load(open(f'out/judges/votes{r}.json'))
    for row,k in key[r].items():
        v=votes[row]['vote'].upper()
        if k['left']==k['right']: ctrl.append((r,row,k['view'],v)); continue
        other=k['left'] if k['right']=='j' else k['right']
        win={'LEFT':k['left'],'RIGHT':k['right']}.get(v,'tie')
        out.setdefault(f"j vs {other}",{}).setdefault(k['view'],[None,None])[int(r)-1]=win
res={'controls':ctrl,'per_view':out,'totals':{}}
for cmp,views in out.items():
    for scope,vs in [('painted7',[v for v in views if v.startswith('head_')]),('all9',list(views))]:
        w=sum(x=='j' for v in vs for x in views[v]); t=sum(x=='tie' for v in vs for x in views[v]); l=2*len(vs)-w-t
        res['totals'][f'{cmp} {scope}']=f'{w}-{l}-{t}'
json.dump(res,open('out/judges/tally.json','w'),indent=1); print(json.dumps(res,indent=1))
