"""Decode two independently submitted, side-swapped ballots."""
import json
from pathlib import Path
from collections import Counter,defaultdict
from lib3d import VIEWS
root=Path('out/judges')
load=lambda file: json.loads((root/file).read_text())
key=load('key.json');rows=defaultdict(lambda:defaultdict(list));controls={};sides={};totals=defaultdict(Counter);extra=defaultdict(Counter)
for reader,answers in key.items():
    votes=load('votes'+reader+'.json')
    assert set(votes)==set(answers)
    correct=0;count=0;s=Counter()
    for code,task in answers.items():
        v=task['view'];left,right=task['left'],task['right']
        vote=votes[code]['vote'].lower()
        assert vote in ['left','right','same','tie']
        winner={'left':left,'right':right,'same':'tie','tie':'tie'}[vote]
        if left==right:
            count+=1;correct+=vote=='same'
        else:
            opp=right if left=='h' else left
            rows[v][opp].append(winner)
            acc=totals if v in VIEWS else extra
            acc[opp][winner]+=1;s[vote]+=1
    controls[reader]=[correct,count];sides[reader]=s
summary=dict(views=rows,painted=totals,rear=extra,controls=controls,real_votes_by_side=sides)
(root/'tally.json').write_text(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2))
