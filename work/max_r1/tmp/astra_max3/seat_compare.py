"""Compare final corrected ribbon frames with the same pre-correction camera frames."""
import json
from pathlib import Path
from PIL import Image
import numpy as np
root=Path('audit/preseat');rows={}
for mode in ['match','eyes','detail']:
    group={}
    for f in sorted((root/mode).glob('*.png')):
        a=np.asarray(Image.open(f).convert('RGB'))
        b=np.asarray(Image.open(Path('audit/am59')/mode/f.name).convert('RGB'))
        diff=np.any(a!=b,2);y,x=np.nonzero(diff)
        group[f.stem]=dict(pixels=len(y),bbox=[int(x.min()),int(y.min()),int(x.max()),int(y.max())] if len(y) else [])
    rows[mode]=group
for mode in ['eyes','detail']:assert all(r['pixels']==0 for r in rows[mode].values()),mode
for name,r in rows['match'].items():
    collar=json.loads(Path('audit/am59_match_diff.json').read_text())[name]['collar_row']
    assert not r['pixels'] or r['bbox'][1]>=collar,name
rows['plates']={}
for r in ('ash','elm'):
    for f in (root/'plates'/r).glob('*.png'):
        a=np.asarray(Image.open(f));b=np.asarray(Image.open(Path('blind/am59')/r/f.name))
        rows['plates'][r+'/'+f.name]=int(np.any(a!=b,2).sum())
Path('audit/am59_seat_comparison.json').write_text(json.dumps(rows,indent=1))
print(rows['match'],rows['plates'])
