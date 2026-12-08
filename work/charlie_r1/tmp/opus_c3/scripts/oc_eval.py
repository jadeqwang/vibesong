"""Astra's ac18 body measures (ac10_evaluate.metrics) for drawing + given tags. usage: oc_eval.py OUT.json TAG..."""
import sys,json;sys.path.insert(0,'.')
from ac10_evaluate import metrics
d={k:metrics(k) for k in ['drawing']+sys.argv[2:]}
json.dump(d,open(sys.argv[1],'w'),indent=1)
keys=['boot_iou','boot_area','sole','dark_sole','knee','ankle','shoulder','tee_hem','hand_iou']
for v in d['drawing']:
    print(v);[print('  %-8s'%t,' '.join(f'{k}={d[t][v][k]}' for k in keys)) for t in d]
