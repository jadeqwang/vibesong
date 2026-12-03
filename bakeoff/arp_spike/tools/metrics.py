# Posture / arm / foot metrics: source BVH window vs ours vs ARP (npz from bvh2npz / dump_glb.py).
#   python metrics.py LABEL TAKE.json SRC.npz name=OUT.npz ...   -> table + out/metrics_LABEL.json
import sys, json, numpy as np

def J(d, n): return d['pos'][:, list(d['names']).index(n)]
def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def ang(a, b): return np.degrees(np.arccos(np.clip(np.sum(unit(a) * unit(b), -1), -1, 1)))

def pitch(seg, fwd):   # sagittal pitch of a segment vs vertical, + = leaning forward
    return np.degrees(np.arctan2(np.sum(seg * fwd, -1), seg[:, 1]))

def analyse(d, cont, fps):
    H = J(d, 'Hips'); hm = 0.5 * (J(d, 'LeftUpLeg') + J(d, 'RightUpLeg'))
    v = np.gradient(hm, axis=0); v[:, 1] = 0
    k = np.ones(61) / 61; vs = np.stack([np.convolve(np.pad(v[:, i], 30, mode='edge'), k, 'valid') for i in range(3)], 1); fwd = unit(vs)
    neck = J(d, 'Neck'); head = J(d, 'Head'); top = J(d, 'HeadTop_End')
    R = {}
    R['trunk_hipmid_neck'] = pitch(neck - hm, fwd)
    R['neck_seg'] = pitch(head - neck, fwd)
    R['head_seg'] = pitch(top - head, fwd)
    R['head_vs_trunk'] = R['head_seg'] - R['trunk_hipmid_neck']
    for s in ('Left', 'Right'):
        R['knee_' + s] = 180 - ang(J(d, s + 'UpLeg') - J(d, s + 'Leg'), J(d, s + 'Foot') - J(d, s + 'Leg'))
        R['elbow_' + s] = 180 - ang(J(d, s + 'Arm') - J(d, s + 'ForeArm'), J(d, s + 'Hand') - J(d, s + 'ForeArm'))
        a = J(d, s + 'Foot'); t = J(d, s + 'ToeBase'); sp = np.linalg.norm(np.diff(np.minimum.reduce([a, t]) if False else a, axis=0)[:, [0, 2]], axis=1) * fps * 100
        c = np.asarray(cont['L' if s == 'Left' else 'R'][:len(sp)], bool)
        R['slide_' + s] = sp[c[:len(sp)]]   # ankle horizontal speed in planted (heel-down) frames, cm/s
        R['heel_y_' + s] = a[:, 1]
    if 'twist' in d:
        for i, n in enumerate(d['twist_names']): R['twist_' + str(n)] = d['twist'][:, i]
    return R

def summ(x):
    x = np.asarray(x, float)
    return dict(mean=float(np.mean(x)), p5=float(np.percentile(x, 5)), p95=float(np.percentile(x, 95)), min=float(np.min(x)), max=float(np.max(x)),
                step_max=float(np.max(np.abs(np.diff(x)))) if len(x) > 1 else 0.0)

label, take = sys.argv[1], json.load(open(sys.argv[2]))
cont = {s: np.array(take['contact'][s]['flag']) for s in 'LR'}
runs = [('src', sys.argv[3])] + [tuple(a.split('=')) for a in sys.argv[4:]]
out = {}
for name, path in runs:
    d = dict(np.load(path)); d['names'] = list(d['names']); fps = float(d['fps'])
    if 'twist_names' in d: d['twist_names'] = list(d['twist_names'])
    R = analyse(d, cont, fps); out[name] = {k: summ(v) for k, v in R.items() if len(v)}
    if 'rest' in d:   # rest-pose posture of the character (glTF rest)
        rs = d['rest']; nm = d['names'] + ['HeadTop_tail']; g = lambda n: rs[nm.index(n)]
        hm = 0.5 * (g('LeftUpLeg') + g('RightUpLeg')); f = np.array([0, 0, 1.0])
        out[name]['rest'] = {'trunk_hipmid_neck': float(pitch((g('Neck') - hm)[None], f[None])[0]),
                             'hips_ahead_of_hipmid_cm': float((g('Hips') - hm)[2] * 100),
                             'neck_seg': float(pitch((g('Head') - g('Neck'))[None], f[None])[0]),
                             'head_seg': float(pitch((g('HeadTop_End') - g('Head'))[None], f[None])[0])}
json.dump(out, open(f'out/metrics_{label}.json', 'w'), indent=1)
keys = ['trunk_hipmid_neck', 'neck_seg', 'head_seg', 'head_vs_trunk', 'knee_Left', 'knee_Right', 'elbow_Left', 'elbow_Right', 'slide_Left', 'slide_Right',
        'twist_LeftArm', 'twist_RightArm', 'twist_LeftForeArm', 'twist_RightForeArm']
print(f'== {label}  (deg; slide cm/s ankle in planted frames)   cols: ' + ' | '.join(n for n, _ in runs))
for k in keys:
    row = []
    for n, _ in runs:
        s = out[n].get(k)
        row.append('-' if s is None else f"mean {s['mean']:6.1f} [{s['min']:6.1f}..{s['max']:6.1f}] p95 {s['p95']:5.1f} stp {s['step_max']:4.1f}")
    print(k.ljust(20) + ' | '.join(r.ljust(44) for r in row))
for n, _ in runs:
    if 'rest' in out[n]: print('rest', n, {k: round(v, 1) for k, v in out[n]['rest'].items()})
