"""Save one exact binary raster for each above-collar RGB difference."""
import json
import sys
from pathlib import Path
import cv2
import numpy as np
tag,base = sys.argv[1:3]
dst=Path('view')/(tag+'_above_collar')
dst.mkdir(exist_ok=True)
records=json.loads(Path(f'metric/out/{tag}/faceproof.json').read_text())
assert len(records)==14
for name,row in records.items():
    a,b=[cv2.imread(f'metric/out/{t}/{name}.png') for t in [tag,base]]
    change=(a!=b).any(2).astype('uint8')*255
    change[row['collar_row']:]=0
    assert np.count_nonzero(change)==row['changed_above_collar']
    cv2.imwrite(str(dst/(name+'.png')),change)
