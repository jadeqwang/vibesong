"""Godot shots for the 7 bun views at the exact v5 framing (1024x1280 padded frame), from proxy/cams.py (r34x1 solved cameras,
arms at rest: pose {} as in the head proof). Ortho size = 1280/k; target moved so the r2 frame sits 256 px below the top."""
import sys, json, numpy as np
sys.path.insert(0, '.'); from lib3d import *
S = {s['name']: s for s in json.load(open(ROOT + '/work/jade_r15/build/r34x1_shots.json'))}
shots = []
for v in VIEWS:
    c = cams.cam(v); k = c.res / c.S * c.s
    T = c.t - c.x * c.dx / k + c.y * (128 + c.dy) / k
    if v == 'head_back':
        f = S['head_front']; yaw, pitch, roll, gaze = 180 + f['yaw'], f['pitch'], -f['roll'], f.get('gaze', [0, 0])
    else:
        s = S[v]; yaw, pitch, roll, gaze = s['yaw'], s['pitch'], s['roll'], s.get('gaze', [0, 0])
    shots.append(dict(name=v, yaw=yaw, pitch=pitch, roll=roll, target=T.tolist(), res=[1024, 1280], pose={}, shapes={}, ortho=1280 / k, gaze=gaze))
json.dump([dict(shots[0], name='zz_settle')] + shots, open('godot_render/shots7.json', 'w'), indent=1); print('ok', len(shots))
