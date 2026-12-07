# make the 4-view neck shot list (front, q34_l, profile_l, back; chin to mid-chest) from Opus's posefixed neck_x55.json
import json; D='/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/'
d=json.load(open(D+'audit/neck_x55.json')); by={s['name']:s for s in d}
out=[by['neck_front'],by['neck_q34_l'],by['neck_profile_l']]; b=json.loads(json.dumps(by['neck_front'])); b['name']='neck_back'; b['yaw']=180; out.append(b)
r=json.loads(json.dumps(by['neck_q34_l'])); r['name']='neck_q34_r'; r['yaw']=-25; out.append(r)
json.dump(out,open(D+'neck_fable/audit/neck4.json','w'),indent=1)
