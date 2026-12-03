# act3 smooth cast: hand-on-object contact numbers from a bakeoff-pose-v1 dump of the cast (tools/build_cast.sh -> <tag>.pose.json).
#   .venv/bin/python tools/cast_contacts.py ../godot_native/out/act3_cast/<tag>.pose.json
# Max: right palm resting on the strat while walking / standing (palm centre height over the guitar top, inside the body outline),
# plug tip to the amp jack at LZ.plug, fretting palm to the neck grip while playing. Palm centre = lerp(Hand, HandMiddle1, 0.55)
# (joint centres: the skin is ~1.5-2 cm further out).
import json, sys, numpy as np
D = json.load(open(sys.argv[1])); M = D['characters']['max']; G = D['props']['guitar_max']
J = M['joints']; P = np.array(M['pos'], float); t = np.array(M['t'], float)
ji = {n: i for i, n in enumerate(J)}
gp = G['points']; gn = gp['names']; GP = np.array(gp['pos'], float); gt = np.array(G['t'], float)
def gpt(n): return GP[:, gn.index(n)]
o, xt, yt, zt = gpt('g_origin'), gpt('g_xtip'), gpt('g_ytip'), gpt('g_ztip')
X = xt - o; Y = yt - o; Z = zt - o; sx = np.linalg.norm(X, axis=1); X /= sx[:, None]; Y /= np.linalg.norm(Y, axis=1)[:, None]; Z /= np.linalg.norm(Z, axis=1)[:, None]
def local(p): d = p - o; return np.stack([np.sum(d * X, 1), np.sum(d * Y, 1), np.sum(d * Z, 1)], 1)
palm = lambda s: P[:, ji[s + 'Hand']] * 0.45 + P[:, ji[s + 'HandMiddle1']] * 0.55
B = G['guitar_shape']['body']; z1 = B['z1']
L = local(palm('Right'))
inside = ((L[:, 0] - B['cx']) / B['a']) ** 2 + (L[:, 1] / B['b']) ** 2 <= 1.0
def win(a, b): return (t >= a) & (t < b)
out = {}
for nm, (a, b) in {'rest_walk_A1_A2 86.39-89.39': (86.392, 89.39), 'rest_stand 91.57-92.32': (91.57, 92.32)}.items():
    m = win(a, b); h = L[m, 2] - z1
    out[nm] = {'palm_over_top_cm': [round(float(h.min() * 100), 1), round(float(np.median(h) * 100), 1), round(float(h.max() * 100), 1)],
               'inside_outline_pct': round(float(inside[m].mean() * 100), 1)}
k = int(np.argmin(np.abs(t - 89.69))); jack = np.array([15.13071, 0.83380, 0.17768])
fing = P[:, ji['RightHandMiddle1']] - P[:, ji['RightHand']]; fing /= np.linalg.norm(fing, axis=1)[:, None]
tip = palm('Right') + fing * 0.09
out['plug_tip_to_jack_cm @89.69'] = round(float(np.linalg.norm(tip[k] - jack) * 100), 1)
out['palm_to_jack_minus_grip_cm @89.69'] = round(float((np.linalg.norm(palm('Right')[k] - jack) - 0.09) * 100), 1)
m = win(89.7, 93.0); gnk = gpt('grip_neck'); dn = np.linalg.norm(palm('Left') - gnk, axis=1)
out['fret_palm_to_grip_neck_cm 89.7-93.0'] = [round(float(dn[m].min() * 100), 1), round(float(np.median(dn[m]) * 100), 1), round(float(dn[m].max() * 100), 1)]
st = gpt('strum'); ds = np.linalg.norm(palm('Right') - st, axis=1)
for nm, (a, b) in {'strum_palm_to_strum_pt_cm hit 89.93-90.09': (89.925, 90.09), 're-hit 91.12-91.40': (91.12, 91.40), 'hey 92.44-93.0': (92.44, 93.0)}.items():
    m = win(a, b); out[nm] = [round(float(ds[m].min() * 100), 1), round(float(np.median(ds[m]) * 100), 1), round(float(ds[m].max() * 100), 1)]
print(json.dumps(out, indent=1))
