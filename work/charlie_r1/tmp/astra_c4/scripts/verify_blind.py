"""Check position reversal and identical controls in the saved blind packets."""
import json,sys
from pathlib import Path
import cv2
import numpy as np
for name in sys.argv[1:]:
    folder=Path(name)
    key=json.loads((folder/'key.json').read_text())
    results=json.loads((folder/'results.json').read_text())['readers']
    sides={}
    for reader,items in key.items():
        for it in items:
            if it['tag']=='control':
                image=cv2.imread(str(folder/reader/f"{it['n']:02}.png"))
                w=image.shape[1]//3
                assert np.array_equal(image[32:,:w],image[32:,-w:])
                r=results[reader][it['n']-1]
                assert r['vote']=='same'
            else:
                k=it['tag'],it['description']
                sides.setdefault(k,[]).append(it['side'])
    assert all(sorted(v)==['A','B'] for v in sides.values())
    print(name,len(sides),'side-swapped items, both controls identified')
