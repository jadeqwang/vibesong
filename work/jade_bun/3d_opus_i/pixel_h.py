"""Pixel audit of h against its starting build f (and the canonical hair-down pin): changes must stay inside the
hair/pencil (accessory) masks; the eye zones must not change."""
import json, sys
from pathlib import Path
import cv2, numpy as np
from lib3d import VIEWS
from pixel_proof_d import read, mask
F = '../3d_astra_f'
def run(tag, ftag):
    result = {}; dest = Path('proof') / (tag + '_masked'); dest.mkdir(exist_ok=True)
    for canon in [False, True]:
        views = [s['name'] for s in json.load(open('out/canon.json'))[1:]] if canon else VIEWS
        for v in views:
            prefix = 'proof_' if canon else ''
            pin = read('../3d/proof/oj_core_j1c' if canon else '../3d/renders/base', v)
            old = read(f'{F}/proof/{ftag}' if canon else f'{F}/renders/{ftag}', v)
            new = read(('proof/' if canon else 'renders/') + tag, v)
            tags = [read('../3d_astra/renders/id_pin', prefix + v), read(f'{F}/renders/id_f', prefix + v), read('renders/id_h', prefix + v)]
            m0, ma, mb = [mask(im, t) for im, t in zip([pin, old, new], tags)]
            changed = (new != old).any(2); outside = changed & ~(ma | mb)
            outside_pin = (new != pin).any(2) & ~(m0 | mb)
            height = 700 if canon else 956
            result[prefix + v] = {'changed_full': int(changed.sum()), 'changed_above_collar': int(changed[:height].sum()),
                                  'outside_accessories_above_collar': int(outside[:height].sum()), 'outside_accessories_full': int(outside.sum()),
                                  'outside_accessories_vs_pin_full': int(outside_pin.sum())}
            d = Path('out') / ('diff_masks_' + tag); d.mkdir(exist_ok=True)
            cv2.imwrite(str(d / (prefix + v + '.png')), changed.astype('uint8') * 255)
            if canon and tag == 'h':
                comp = new.copy(); m = m0 | mb; comp[m] = pin[m]; cv2.imwrite(str(dest / (v + '.png')), comp)
    for v in ['rear34_l', 'rear34_r']:
        old = read(f'{F}/renders/{ftag}', v); new = read(f'renders/{tag}', v)
        ma = mask(old, read(f'{F}/renders/id_f', v)); mb = mask(new, read('renders/id_h', v))
        changed = (old != new).any(2)
        result[v] = {'changed_full': int(changed.sum()), 'changed_above_collar': int(changed[:700].sum()), 'outside_accessories_full': int((changed & ~(ma | mb)).sum())}
    Path(f'out/pixels_{tag}.json').write_text(json.dumps(result, indent=2)); print(json.dumps(result))
    assert all(r['outside_accessories_full']==0 for r in result.values())
if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2])
