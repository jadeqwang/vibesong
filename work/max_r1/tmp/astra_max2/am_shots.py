"""Use the original calibrated guitar cameras and both diagnostic eye crops."""
import json,sys
from pathlib import Path
from xmg_rig import Rig
a=Path('../astra_guitar');tag=sys.argv[1];d=json.load(open(f'build/{tag}_pose.json'))
orig=json.load(open(a/'audit/ag14_match.json'))
r=Rig(f'build/{tag}.glb',meshes=());q,x=r.fk(d['pose']);mid=(x['LeftEye']+x['RightEye'])/2
eyes=[dict(orig[0],name='eye_'+str(yaw)+'_'+str(pitch),yaw=yaw,pitch=pitch,target=mid.tolist(),ortho=.115,res=[640,360]) for yaw,pitch in [(-16,0),(0,0),(24,0),(-35,0),(-60,0),(48,0),(85,0),(-16,12),(-16,-12)]]
def shots(name,group):
 out=[dict(s,pose=d['pose'],gaze=d['gaze'],shapes={'FretGaze':1.}) for s in group]
 Path(f'audit/{tag}_{name}.json').write_text(json.dumps(out,indent=1))
shots('match',orig)
shots('eyes',eyes)
shots('hands',json.load(open(a/'audit/ag14_hands.json')))
old=json.load(open(a/'build/ag14_pose.json'))
Path('audit/am_base_eyes.json').write_text(json.dumps([dict(s,pose=old['pose'],gaze=old['gaze'],shapes={}) for s in eyes],indent=1))
