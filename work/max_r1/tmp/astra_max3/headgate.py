"""Check exact image equality above each build's own upper collar against its starting GLB."""
import sys,json
import numpy as np
import cv2
from pathlib import Path
from headgate_helpers import collar
tag,base=sys.argv[1:];root=Path('audit')/tag;ref=Path('../astra_max2/audit')/base
rows={}
def pixels(p):return cv2.imread(str(p)).astype(int)
for fn in sorted((ref/'scored').glob('*.png')):
    delta=np.any(pixels(root/'scored'/fn.name)!=pixels(fn),axis=2)
    c=[collar(f/'scored_id'/fn.name) for f in (ref,root)]
    rows[fn.name]=dict(collar_rows=c,above=[int(delta[:y].sum()) for y in c])
Path(f'audit/{tag}_canonical_pixels.json').write_text(json.dumps(rows,indent=1))
assert len(rows)==13 and all(r['above']==[0,0] for r in rows.values()),rows
print('13 views, zero pixels above both collar lines vs',base)
