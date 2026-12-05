# r4/zshots.py OUT.json [KEYSHAPES json] : judge zoom shots on the M4 cameras: 'top_VIEW' = 2x on the hair (all 9 views), 'nape_VIEW' = 2.5x behind the ear (profiles, back)
import sys, json; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/hair2'); from lib import *
K = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
REGZ = {'top': (2.0, {v: [0, 0.0, 1.565] for v in VALL}), 'nape': (2.5, {'head_profile_l': [0.07, 0.03, 1.47], 'head_profile_r': [-0.07, 0.03, 1.47], 'head_back': [0, 0.05, 1.47]})}
out = [dict(SH['head_front'], name='zz_settle')]
for r, (z, d) in REGZ.items():
    for v, c in d.items():
        sh = dict(SH[v], name=f'{r}_{v}', target=[float(x) for x in b2g(np.array(c, float))], ortho=SH[v]['ortho'] / z); sh['shapes'] = dict(K.get(v, {})); out.append(sh)
json.dump(out, open(sys.argv[1], 'w'), indent=1); print(len(out), 'shots')
