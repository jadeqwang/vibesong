# free_mocap: any BVH -> playthru-skel-v1 (character "bvh"), then playthru motion/skel2take.py with a per-skeleton map
# (specs/accad_smplmap.json, specs/100style_smplmap.json) -> take. Skel joint = BVH joint: position = joint world position, rotation = joint
# world rotation (identity at the BVH rest = its offsets, as skel2take expects). Units -> metres with --scale (default 0.01 = cm).
#   .venv/bin/python -I bakeoff/free_mocap/tools/bvh2skel.py IN.bvh OUT.skel.json [--from s --to s] [--fps 60] [--scale 0.01]
import json, argparse, numpy as np


def R(ax, a):
    c, s = np.cos(a), np.sin(a)
    return {'X': np.array([[1, 0, 0], [0, c, -s], [0, s, c]]), 'Y': np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]),
            'Z': np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])}[ax]


def parse(p):
    tok = open(p).read().split(); i = 0; joints = []; stack = []; chans = []
    while tok[i] != 'MOTION':
        t = tok[i]
        if t in ('ROOT', 'JOINT'):
            joints.append({'name': tok[i + 1], 'parent': stack[-1] if stack else -1, 'ch': []}); i += 2; continue
        if t == 'End':
            joints.append({'name': None, 'parent': stack[-1], 'ch': []}); i += 2; continue
        if t == '{': stack.append(len(joints) - 1)
        elif t == '}': stack.pop()
        elif t == 'OFFSET': joints[stack[-1]]['off'] = np.array(list(map(float, tok[i + 1:i + 4]))); i += 4; continue
        elif t == 'CHANNELS':
            n = int(tok[i + 1]); joints[stack[-1]]['ch'] = tok[i + 2:i + 2 + n]; i += 2 + n; continue
        i += 1
    nf = int(tok[i + 2]); ft = float(tok[i + 5]); vals = np.array(list(map(float, tok[i + 6:])), float)
    return joints, nf, ft, vals.reshape(nf, -1)


ap = argparse.ArgumentParser(); ap.add_argument('bvh'); ap.add_argument('out'); ap.add_argument('--from', dest='a', type=float, default=None)
ap.add_argument('--to', dest='b', type=float, default=None); ap.add_argument('--fps', type=float, default=60.0); ap.add_argument('--scale', type=float, default=0.01)
A = ap.parse_args()
J, nf, ft, M = parse(A.bvh); src_fps = 1.0 / ft
step = max(1, int(round(src_fps / A.fps))); idx = list(range(0, nf, step))
if A.a is not None: idx = [i for i in idx if i * ft >= A.a]
if A.b is not None: idx = [i for i in idx if i * ft <= A.b]
named = [k for k, j in enumerate(J) if j['name']]; col = 0
for j in J: j['c0'] = col; col += len(j['ch'])
rest = {}
for k in named:   # rest positions
    p = np.zeros(3); q = k
    while q >= 0: p = p + J[q]['off'] * (0 if J[q]['parent'] < 0 else 1); q = J[q]['parent']
    rest[J[k]['name']] = (p * A.scale)
low = min(v[1] for v in rest.values())
ends = {J[k]['parent']: J[k]['off'] for k in range(len(J)) if J[k]['name'] is None}
frames = []
for i in idx:
    row = M[i]; Wr = {}; Wp = {}; outr = []
    for k in named:
        j = J[k]; rot = np.eye(3); pos = np.zeros(3)
        for c, ch in enumerate(j['ch']):
            v = row[j['c0'] + c]
            if ch.endswith('position'): pos['XYZ'.index(ch[0])] = v
            else: rot = rot @ R(ch[0], np.radians(v))
        if j['parent'] < 0: Wp[k] = pos * A.scale; Wr[k] = rot
        else:
            pp = j['parent']; Wp[k] = Wp[pp] + Wr[pp] @ (j['off'] * A.scale); Wr[k] = Wr[pp] @ rot
        Mx = np.eye(4); Mx[:3, :3] = Wr[k]; Mx[:3, 3] = Wp[k]; outr += Mx.T.reshape(-1).round(6).tolist()
    frames.append(outr)
names = [J[k]['name'] for k in named]
def sole(foot, toe):
    a = rest[foot]; t = rest[toe]; h = a[1] - low; f = t - a
    return {'joint': foot, 'points': [[0, -h, -0.04], [0, -h, 0.0], [float(f[0]), -h, float(f[2])]]}
fl = 'LeftFoot' if 'LeftFoot' in rest else 'LeftAnkle'; tl = 'LeftToeBase' if 'LeftToeBase' in rest else 'LeftToe'
S = {'format': 'playthru-skel-v1', 'fps': src_fps / step, 't0': 0.0, 'units_per_m': 1.0, '_source': {'kind': 'bvh', 'file': A.bvh.split('/')[-1], 'from_s': idx[0] * ft},
     'characters': {'bvh': {'joints': names, 'rest': {n: rest[n].round(6).tolist() for n in names},
                            'soles': {'L': sole(fl, tl), 'R': sole(fl.replace('Left', 'Right'), tl.replace('Left', 'Right'))}, 'frames': frames}}}
json.dump(S, open(A.out, 'w')); print('BVH2SKEL', A.bvh.split('/')[-1], len(frames), 'frames @', round(src_fps / step, 2), 'height', round(max(v[1] for v in rest.values()) - low, 3), 'm')
