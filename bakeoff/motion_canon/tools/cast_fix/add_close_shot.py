# add a close "hands" shot to godot/shots_<cand>.json: same side-3/4 track as the bench shot, nearer and at chest height.
#   add_close_shot.py <cand> [dist 1.5] [height 1.1] [look_y 1.0] [name hands]
import json, sys, math, os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
c = sys.argv[1]; dist = float(sys.argv[2]) if len(sys.argv) > 2 else 1.5; h = float(sys.argv[3]) if len(sys.argv) > 3 else 1.1
ly = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0; name = sys.argv[5] if len(sys.argv) > 5 else 'hands'
p = f'{R}/godot/shots_{c}.json'; S = json.load(open(p)); b = S['shots']['bench']
yaw = math.radians(24.0)
pos = []; q = []
for P in b['pos']:
    x0 = P[0] - 3.7 * math.sin(yaw)       # the bench track's target x
    cx, cz = x0 + dist * math.sin(yaw), dist * math.cos(yaw)
    pitch = math.atan2(ly - h, dist)
    cy, sy, cp, sp = math.cos(yaw / 2), math.sin(yaw / 2), math.cos(pitch / 2), math.sin(pitch / 2)
    pos.append([cx, h, cz]); q.append([cy * sp, sy * cp, -sy * sp, cy * cp])
S['shots'][name] = dict(b, pos=pos, quat_xyzw=q, fov_y_deg=[30.0] * len(pos))
json.dump(S, open(p, 'w')); print('shot', name, 'added to', p)
