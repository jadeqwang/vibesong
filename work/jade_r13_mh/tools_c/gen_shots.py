import json, sys, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EX = json.load(open(f'{R}/godot/expr_c.json'))
dev = 'dev' in sys.argv
pose = {} if dev else {"LeftArm": [0, 0, -68], "RightArm": [0, 0, 68]}
rest = EX['rest']; blink = dict(rest, **{"u_eye-left-closure": 1.0, "u_eye-right-closure": 1.0})
def sh(name, yaw, shapes, **kw):
    d = dict(name=name, yaw=yaw, ortho=0.34, shapes=shapes, pose=pose); d.update(kw); return d
body = dict(ortho=1.8, target=[0, 0.82, 0], res=[720, 1080])
S = [sh('face_front', 0, rest), sh('face_q34', -35, rest), sh('face_side', -90, rest), sh('expr_sing', -25, EX['sing']), sh('expr_smile', 0, EX['smile']),
     sh('expr_blink', -25, blink), sh('expr_sing_front', 0, EX['sing']), sh('expr_O', 25, EX['O']), sh('expr_surprised', 0, EX['surprised'])]
if 'quick' not in sys.argv:
    S += [sh('body_front', 0, rest, **body), sh('body_q34', -35, rest, **body), sh('body_side', -90, rest, **body), sh('body_back', 180, rest, **body)]
    S += [sh('vis_' + v, 0, EX[v], ortho=0.24, res=[540, 540]) for v in 'AIUEO']
    S += [sh('turn_face', 0, rest, ortho=0.36, res=[720, 720], frames=72), sh('turn_body', 0, rest, frames=72, **body)]
json.dump(S, open(f'{R}/godot/shots_{"quick" if "quick" in sys.argv else "final"}{"_dev" if dev else ""}_c.json', 'w'), indent=0)
