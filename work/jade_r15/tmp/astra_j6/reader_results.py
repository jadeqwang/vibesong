"""Decode the fresh side-swapped judgments and their identical controls."""
import json
from pathlib import Path
VOTES={'full':('LRRRT','RTLLR'),'soles':('TTTTT','TTTTT'),'panels':('LLTRT','TRRLT'),
       'placement':('TTTRR','TTLLT'),'fabric':('RTLR','RTLL'),
       'sleeve':('RTLLL','RRTLR'),'alignment':('RLRTL','RLTRR'),
       'fitted':('LTLLL','RRTRL'),'detail':('LRLTR','RTRLL'),'turn':('RRLTL','LRLRT')}
def decode(name,votes):
    key=json.loads(Path('readers',name+'_key.json').read_text())
    totals={k:0 for k in ['candidate','baseline','tie']}
    data={};controls=0
    for card,e in key.items():
        reader,case=card.split('/');answer=votes[int(reader[1:])-1][int(case[4:])-1]
        pick={'L':'left','R':'right','T':'tie'}[answer]
        if e['left']==e['right']:
            assert pick=='tie', (name,card)
            controls+=1;winner='control tie'
        else:
            winner='tie' if pick=='tie' else {'cand':'candidate','base':'baseline'}[e[pick]]
            totals[winner]+=1
        data[card]=dict(view=e['view'],choice=pick,result=winner)
    return dict(totals=totals,controls_tied=controls,cases=data)
if __name__=='__main__':
    print(json.dumps({k:decode(k,v) for k,v in VOTES.items()},indent=1))
