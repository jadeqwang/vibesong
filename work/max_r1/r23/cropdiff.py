# r23/cropdiff.py : per tag, changed px in the 2x eye crop (r23/mkpack ey crop, native 448) vs r23b, >12 summed RGB -> tmp/r23/cropdiff.json
import json, sys, numpy as np, cv2
sys.argv = ['x', 'x', 'x', 'x', 'mode=ey', 'seed=0', 'names=a']; exec(open('r23/mkpack.py').read().split('rnd.shuffle')[0])
out = {}
for t in ('r23l', 'r23e', 'r23c', 'r23m'):
    out[t] = {}
    for n in SH:
        if not n.startswith('w_'): continue
        a, b = get('tmp/r23/o_r23b', n), get(f'tmp/r23/o_{t}', n); d = int((np.abs(a.astype(int) - b).sum(2) > 12).sum())
        if d: out[t][n] = d
    print(t, len(out[t]), 'ge40', sum(v >= 40 for v in out[t].values()), sorted(out[t].items(), key=lambda x: -x[1])[:12])
json.dump(out, open('tmp/r23/cropdiff.json', 'w'), indent=1)
