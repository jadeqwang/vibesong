"""Apply judged joint rotations to the specified views of Opus's unchanged turnaround shots."""
import argparse,json
from pathlib import Path
parser=argparse.ArgumentParser()
parser.add_argument('output')
parser.add_argument('picks',nargs='*',help='view=shot_file')
args=parser.parse_args()
shots=json.loads(Path('tmp/all8boot.json').read_text())
picks={}
for spec in args.picks:
    view,path=spec.split('=',1)
    opts=json.loads(Path(path).read_text())
    picks[int(view)]=next(s['pose'] for s in opts if s['name']=='xcc_body_p'+view)
for s in shots:
    view=int(s['name'][-1])
    if view in picks:
        changes={k for k in s['pose']|picks[view] if s['pose'].get(k)!=picks[view].get(k)}
        assert changes<={s+b for s in ('Left','Right') for b in ('UpLeg','Leg','Foot','ToeBase')}
        s['pose']=picks[view]
Path(args.output).write_text(json.dumps(shots,indent=1)+'\n')
