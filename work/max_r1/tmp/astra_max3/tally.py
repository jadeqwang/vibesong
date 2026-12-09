import json
from pathlib import Path
result={}
for f in ['first_verdicts','sleeve_trial_verdicts','grain_verdicts','phase_verdicts','roof_verdicts','release_verdicts']:
    p=Path('audit/'+f+'.json')
    if not p.exists():continue
    for tag,readers in json.loads(p.read_text()).items():
        keys=json.loads(Path('audit/'+tag+'_key.json').read_text())
        out=dict(new=0,before=0,tie=0,control_ties=0,controls=0,by_view={})
        for reader,verdict in readers.items():
            side=reader.split('_')[-1]
            for (_,v),(vote,confidence,reason) in zip(keys[side].items(),verdict,strict=True):
                if v['view']=='repeat':
                    out['controls']+=1;out['control_ties']+=vote=='tie';continue
                select='tie' if vote=='tie' else v['choices']['AB'.index(vote)]
                out[select]+=1;out['by_view'].setdefault(v['view'],[]).append([reader,select,confidence])
        result[tag]=out
Path('audit/blind_totals.json').write_text(json.dumps(result,indent=1))
print({k:[v['new'],v['before'],v['tie']] for k,v in result.items()})
