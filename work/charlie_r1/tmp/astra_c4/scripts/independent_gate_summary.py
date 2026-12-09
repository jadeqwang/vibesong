"""A compact table of isolated gates and the unmodified scorer's primary-cell totals."""
import json,sys
from pathlib import Path
tags=sys.argv[1:]
d={}
for tag in tags:
    path=Path('metric/out')/tag
    rows=json.loads((path/'faceproof.json').read_text())
    log=Path(tag+'.score.log').read_text()
    assert len(rows)==14
    entry={'views':13,'extra_neutral_blink':1,'above_collar_scored':sum(r['changed_above_collar'] for n,r in rows.items() if n!='zz_neutral_blink'),
           'above_collar_extra_blink':rows['zz_neutral_blink']['changed_above_collar'],'inside_face_all':sum(r['changed_in_face'] for r in rows.values())}
    for k,s in [('unmasked',''),('masked','_m')]:
        assert any(l.strip()==f'CELLS {tag}{s} 39/39' for l in log.splitlines()),tag
        entry[k]='39/39'
    d[tag]=entry
Path('head_gates.json').write_text(json.dumps(d,indent=1)+'\n')
