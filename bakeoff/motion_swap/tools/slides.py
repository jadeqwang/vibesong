# list contact runs with slide > X cm for one hero from a cast pose dump + the cast timemap copy (out/qa/tm_drop_<hero>.json)
#   slides.py <pose.json> <hero> [min_cm=1.5] [tm=out/qa/tm_drop_<hero>.json]
import json, sys, numpy as np
D = json.load(open(sys.argv[1])); h = sys.argv[2]; mn = float(sys.argv[3]) if len(sys.argv) > 3 else 1.5
tm = json.load(open(sys.argv[4] if len(sys.argv) > 4 else f'out/qa/tm_drop_{h}.json')); C = D['characters'][h]
P = np.array(C['pos']); t = np.array(C['t']); ji = {n: i for i, n in enumerate(C['joints'])}
for side, s in (('left', 'Left'), ('right', 'Right')):
    xz = P[:, ji[s + 'Foot']][:, [0, 2]]
    for c0, c1 in tm['contacts'][side]:
        m = (t >= c0 + 0.025) & (t <= c1 - 0.025)
        if m.sum() < 3: continue
        sl = float(np.max(np.linalg.norm(xz[m] - xz[m][0], axis=1)) * 100)
        if sl > mn: print(f'{h} {side:5s} {c0:8.3f}-{c1:8.3f} slide {sl:5.1f} cm')
