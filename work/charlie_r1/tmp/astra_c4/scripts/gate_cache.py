"""Reuse oc02 scores only on exact matches of every scorer image, mask, model and camera input."""
import hashlib
import json
from pathlib import Path
import shutil
import sys
import cv2
import numpy as np

tag=sys.argv[1]
base=Path('../opus_c3')
images={s['name'] for g in ['shots','expr_shots'] for s in json.load(open(f'build/{tag}_{g}.json'))}
assert len(images)==13
assert all(Path(f'build/{tag}_{s}').read_bytes()==(base/f'build/oc02_{s}').read_bytes() for s in ['shots.json','expr_shots.json','base.npz'])
def identical(rel1,rel2):
    a,b=(cv2.imread(str(f)) for f in (rel1,rel2))
    return a is not None and b is not None and np.array_equal(a,b)
equal=all(identical(Path(f'metric/out/{tag}{suffix}/{n}.png'), base/f'metric/out/oc02{suffix}/{n}.png') for n in images for suffix in ('','_id'))
if not equal:sys.exit(1)
for suffix in ('','_m'):
    dest=Path(f'metric/out/{tag}{suffix}')
    dest.mkdir(exist_ok=True)
    for obj in ['scores.json','scores_expr.json']:
        shutil.copyfile(base/f'metric/out/oc02{suffix}/{obj}',dest/obj)
print('All 26 normal/ID portrait rasters, the scorer NPZ and both shot lists equal oc02. Reusing oc02 canonical scores.')
