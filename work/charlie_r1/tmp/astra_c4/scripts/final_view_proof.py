"""Check the merged image against each independent parent on its own region."""
import cv2,json,sys
import numpy as np
from pathlib import Path
body,head,tag=sys.argv[1:4]
rows={}
for i in range(4):
    f=f'xcc_body_p{i}.png'
    a,h,b,n=[cv2.imread(str(Path('r_'+t)/f)) for t in ('oc02',head,body,tag)]
    old=a.astype(int);body_only=b.astype(int);delta=h.astype(int)-old
    # The cluster of changed RGB pixels due to the hair tint must match the standalone tag.
    eq=np.array_equal(n.astype(int)-body_only,delta)
    rows[i]=dict(merged_minus_body_equals_hair_minus_oc02=eq, changed=int(np.any(delta!=0,axis=2).sum()))
    assert eq,rows[i]
Path(tag+'_union.json').write_text(json.dumps(rows,indent=1)+'\n')
