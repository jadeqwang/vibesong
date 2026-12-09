"""Decode the two position-swapped reader packets. Record votes, controls and totals."""
import json,sys
from pathlib import Path
folder=Path(sys.argv[1])
keys=json.loads((folder/'key.json').read_text())
answers=json.loads((folder/'votes.json').read_text())
data={}; totals={}
for reader in keys:
    rows=keys[reader]
    votes=answers[reader]
    assert len(votes)==len(rows)
    for row,vote in zip(rows,votes):
        assert vote in ('A','B','same')
        result=('same' if vote=='same' else 'win' if vote==row['side'] else 'loss')
        data.setdefault(reader,[]).append({**row,'vote':vote,'result':result})
        counts=totals.setdefault(row['tag'],dict(win=0,loss=0,same=0))
        counts[result]+=1
print(totals)
(folder/'results.json').write_text(json.dumps(dict(totals=totals,readers=data),indent=1)+'\n')
