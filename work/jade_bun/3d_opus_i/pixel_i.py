"""Pixel audit of a bun-i build against its starting h build: every changed pixel must lie inside the union of the
old and new hair/pencil (accessory) ID masks; eye zones must not change.  usage: pixel_i.py NEW_TAG OLD_SHEET_DIR OLD_CANON_DIR
(sheet: renders/NEW_TAG, canon: proof/NEW_TAG; old masks from h's id_h, new from renders/id_i)"""
import json, sys
from pathlib import Path
import cv2, numpy as np
from pixel_proof_d import read, mask
tag, old_sheet, old_canon = sys.argv[1:4]
IDH = '../3d_astra_h/renders/id_h'; IDI = 'renders/id_i'
res = {}; d = Path('out') / ('diff_masks_' + tag); d.mkdir(exist_ok=True)
for canon in (False, True):
    shots = json.load(open('out/canon.json' if canon else 'out/shots.json'))[1:]
    for s in shots:
        v = s['name']; pre = 'proof_' if canon else ''
        old = read(old_canon if canon else old_sheet, v); new = read(('proof/' if canon else 'renders/') + tag, v)
        # the h ID renders were made on the bare build; accessory masks are the same geometry for the jacket build
        oldbare = read('../3d_astra_h/proof/h' if canon else '../3d_astra_h/renders/h', v)
        newbare = read('proof/i' if canon else 'renders/i', v)
        ma = mask(oldbare, read(IDH, pre + v)); mb = mask(newbare, read(IDI, pre + v))
        ch = (new != old).any(2); out = ch & ~(ma | mb)
        collar = 700 if (canon or not v.startswith('head_')) else 956
        res[pre + v] = dict(changed_full=int(ch.sum()), changed_above_collar=int(ch[:collar].sum()),
                            outside_accessories_full=int(out.sum()), outside_accessories_above_collar=int(out[:collar].sum()))
        cv2.imwrite(str(d / (pre + v + '.png')), (ch * 255).astype('uint8'))
Path(f'out/pixels_{tag}.json').write_text(json.dumps(res, indent=1))
print(tag, 'max outside', max(r['outside_accessories_full'] for r in res.values()), 'per view changed_above_collar', {k: r['changed_above_collar'] for k, r in res.items()})
