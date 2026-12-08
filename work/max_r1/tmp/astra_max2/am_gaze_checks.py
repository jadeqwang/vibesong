"""Check the original diagnostic angles and the small range around the new fretting gaze."""
import json,sys
from pathlib import Path
tag=sys.argv[1]
final=json.loads(Path(f'build/{tag}_pose.json').read_text())
shots=json.loads(Path(f'audit/{tag}_eyes.json').read_text())
pitch,yaw=final['gaze']
for mode,positions in [('gaze_sweep',[(36.89,21.62),(0,0),(12.68,-.79),(12,12),(17,12),(20,16),(23,16)]),
                       ('gaze_hold',[(pitch,yaw),(pitch-5,yaw),(pitch+5,yaw),(pitch,yaw-6),(pitch,yaw+6)])]:
    out=[]
    for i,(p,y) in enumerate(positions):
        for a in (-16,0,24):
            s=next(x for x in shots if x['yaw']==a and x['pitch']==0)
            # The optical shape is authored for the playing clip. The exploratory
            # low-angle probe includes its active state to show its useful range.
            out.append(dict(s,name=f'step_{i}_view_{a}',gaze=[p,y]))
    Path(f'audit/{tag}_{mode}.json').write_text(json.dumps(out))
