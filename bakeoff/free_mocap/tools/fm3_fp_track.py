# fm3 (Jade fork): first-person eye track for a REVIEW cast (copy of motion_swap/tools/fp_track.py, parameterised): measures (engine FP
# camera - smooth eye) per frame over the FP shot from that cast's dump (removing the offsets the dump already had, read from <cast>/jade.json),
# smooths it and writes piecewise cross-faded windows to OUT (never cast/); build the cast with FP_OFFSET_JSON=OUT (tools/v2_cast.py) so her
# eyes stay on the camera whatever body take plays (fm2 defect: a new body walked into the camera, the lens filled with her jacket).
#   .venv/bin/python bakeoff/free_mocap/tools/fm3_fp_track.py <pose.json> <cast dir name> <OUT.json> [step_s=0.1]
import json, sys, os, numpy as np
A = '/home/jade/Documents/vibesong/bakeoff/act3_cast'; BL = 0.08
H = json.load(open(f'{A}/../drop_oracle/world_v2a/hero_tracks.json')); T = np.array(H['t'], float)
D = json.load(open(sys.argv[1])); C = D['characters']['jade']; t = np.array(C['t']); ji = {n: i for i, n in enumerate(C['joints'])}
st = float(sys.argv[4]) if len(sys.argv) > 4 else 0.1
cfg = json.load(open(f'{A}/{sys.argv[2]}/jade.json')); OUTP = sys.argv[3]
def s01(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def applied(tt):
    v = np.zeros(3)
    for ow in cfg.get('offsets', []):
        a0, a1 = ow['window']; bl = max(ow.get('blend_s', 0.3), 1e-4)
        v += np.array(ow['vector']) * s01((tt - a0) / bl) * (1 - s01((tt - (a1 - bl)) / bl))
    return v
ts, d = [], []
for tt in np.arange(103.60, 104.57, 1 / 60):
    j = int(np.argmin(abs(t - tt))); p = C['pos'][j]
    if p is None or p[ji['Head']] is None: continue
    P = {n: np.array(p[ji[n]], float) for n in ('Head', 'Neck', 'LeftShoulder', 'RightShoulder')}
    k = int(np.argmin(abs(T - tt))); cam = np.array(H['cam'][k]['pos']) / 44.375
    nk = P['Head'] - P['Neck']; f2 = np.cross(P['LeftShoulder'] - P['RightShoulder'], [0, 1, 0]); f2 /= np.linalg.norm(f2)
    eye = P['Head'] + nk / np.linalg.norm(nk) * 0.09 + f2 * 0.08
    ts.append(tt); d.append(cam - (eye - applied(tt)))
ts = np.array(ts); d = np.array(d)
k = np.exp(-0.5 * (np.arange(-9, 10) / 4.0) ** 2); k /= k.sum(); ds = np.stack([np.convolve(np.pad(d[:, i], 9, mode='edge'), k, mode='valid') for i in range(3)], 1)
fp0, fp1 = 103.581, 104.803; edges = list(np.arange(fp0, fp1, st)) + [fp1]; W = []
for i in range(len(edges) - 1):
    a, b = edges[i], edges[i + 1]; c = 0.5 * (a + b); v = ds[int(np.argmin(abs(ts - min(c, ts[-1]))))]
    W.append([round(a, 4), round(b + (BL if i < len(edges) - 2 else 0), 4), list(np.round(v, 4))])
J = json.load(open(f'{A}/cast/v2_fp_offset.json')); J['windows'] = W; J['windows_blend_s'] = BL
J['_doc_windows'] = f'piecewise (camera - smooth eye) over the FP shot from {sys.argv[1]} (motion_swap/tools/fp_track.py), cross-faded {BL} s'
json.dump(J, open(OUTP, 'w'), indent=1)
print('fp windows', [(w[0], w[2]) for w in W], 'spread raw p10/p90', np.round(np.percentile(d, [10, 90], 0), 3).tolist())
