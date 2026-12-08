"""Create matched playing-pose controls and cloth-ID cameras."""
from pathlib import Path
import json,sys
tag=sys.argv[1];old=json.load(open('../astra_guitar/build/ag14_pose.json'))
eyes=json.load(open(f'audit/{tag}_eyes.json'));full=json.load(open(f'audit/{tag}_match.json'))
for mode,ss in [('eyes',eyes),('match',full)]:
 ctrl=[dict(s,shapes={},gaze=old['gaze']) for s in ss]
 Path(f'audit/{tag}_{mode}off.json').write_text(json.dumps(ctrl))
