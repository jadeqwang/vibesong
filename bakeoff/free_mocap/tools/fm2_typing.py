# free_mocap round 2 (Jade typing, stage T1): a reach-track typing layer from a mocap clip (CMU 79_85 'typing on a laptop'): each wrist's
# motion in the clip's chest frame (minus its mean over the source window, scaled to the hero) added to the palm HOLD from a cast pose dump
# (a cast built without a typing track), same file format as act3_cast/tools/st_typing.py (st_cast.py reads it via ST_TYPING_TRACK).
#   fm2_typing.py <pose.json> <clip take> <src start> <out.json> [scale 0.866] [gain 1.0]
import json, sys, numpy as np
D = json.load(open(sys.argv[1])); x = D['characters']['jade']; t = np.array(x['t']); J = x['joints']; P = np.array(x['pos'])
T = json.load(open(sys.argv[2])); n = T['names']; C = np.array(T['P']); fs = T['fps']; s0 = float(sys.argv[3])
sc = float(sys.argv[5]) if len(sys.argv) > 5 else 0.866; gain = float(sys.argv[6]) if len(sys.argv) > 6 else 1.0
WIN = (111.30, 111.64); RATE = 120.0; tt = np.arange(WIN[0], WIN[1] + 1e-6, 1 / RATE)


def frame(l, r, lo, hi):   # chest frame columns: x = subject's left, y = up (spine), z = forward
    xa = l - r; ya = hi - lo; xa = xa - ya * np.sum(xa * ya, -1, keepdims=True) / np.sum(ya * ya, -1, keepdims=True)
    xa /= np.linalg.norm(xa, axis=-1, keepdims=True); ya /= np.linalg.norm(ya, axis=-1, keepdims=True); za = np.cross(xa, ya)
    return np.stack([xa, ya, za], -1)


ts = s0 + (tt - WIN[0]); k = np.clip(np.round(ts * fs).astype(int), 0, len(C) - 1)
Fc = frame(C[k, n.index('L_Shoulder')], C[k, n.index('R_Shoulder')], C[k, n.index('Spine3')], C[k, n.index('Neck')])
Fj = frame(*[np.stack([np.interp(tt, t, P[:, J.index(j), d]) for d in range(3)], 1) for j in ('LeftArm', 'RightArm', 'Spine2', 'Neck')])
out = {'_doc': 'free_mocap/tools/fm2_typing.py', 'src': [sys.argv[2].split('/')[-1], s0, s0 + WIN[1] - WIN[0]], 'window': list(WIN), 't0': WIN[0], 'rate': RATE,
       'tap_m': 0.0, 'hands': {}}
for side, cs in (('Right', 'R'), ('Left', 'L')):
    palm = 0.5 * (P[:, J.index(side + 'Hand')] + P[:, J.index(side + 'HandMiddle1')]); p = np.stack([np.interp(tt, t, palm[:, d]) for d in range(3)], 1)
    w = C[k, n.index(cs + '_Wrist')] - C[k, n.index('Spine3')]; loc = np.einsum('fji,fj->fi', Fc, w); loc -= loc.mean(0)
    # fade the motion in / out over 40 ms so the layer starts and ends on the hold
    f = np.clip(np.minimum(tt - WIN[0], WIN[1] - tt) / 0.04, 0, 1)[:, None]
    d = np.einsum('fij,fj->fi', Fj, loc * sc * gain) * f; p += d
    out['hands'][side] = np.round(p, 4).tolist()
    print(side, 'motion range cm', (100 * (d.max(0) - d.min(0))).round(1), 'max from hold cm', round(100 * float(np.linalg.norm(d, axis=1).max()), 1))
json.dump(out, open(sys.argv[4], 'w'))
