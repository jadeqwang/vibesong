# act3 smooth cast, verse 2: hand-object contact numbers (hard-shots: hands drive, objects supported, no hovering / through-fingers)
# from a cast dump: <tag>.props.json (godot_native/tools/act3_cast_dump.gd --props_out: reach palm frames + targets, hand-held prop tips)
# and <tag>.pose.json (Max's strat frame).   .venv/bin/python tools/v2_contacts.py ../godot_native/out/act3_cast/<tag>
import json, sys, os, numpy as np
B = sys.argv[1]; R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PS = json.load(open(B + '.props.json')); T = np.array(PS['t'])
def rows(h, k): return np.array(PS['c'][h][k], float)
def win(a, b): return (T >= a) & (T < b)
def st(x): return [round(float(np.min(x)), 1), round(float(np.median(x)), 1), round(float(np.max(x)), 1)]
out = {}
tmj = json.load(open(f'{R}/cast/tm_drop_jade.json'))['_v2']; tmc = json.load(open(f'{R}/cast/tm_drop_charlie.json'))['_v2']; tmm = json.load(open(f'{R}/cast/tm_drop_max.json'))['_v2']
# ---- Jade: graphite tip on the cog at the poke; palms on the tripod legs (achieved vs target palm centre)
J = PS['c']['jade']; pen = next(n for n in J if n.startswith('hand_prop_') and n.endswith('_R'))
tip = rows('jade', pen)[:, :3]; tt = np.array(tmj['poke']['tip_target_m']); m = win(96.12, 96.30)
dist = np.linalg.norm(tip - tt, axis=1) * 100
k = int(np.argmin(np.abs(T - tmj['poke']['hit'])))
out['jade poke: graphite tip -> cog-top target cm (@hit, min 96.12-96.30)'] = [round(float(dist[k]), 1), round(float(dist[m].min()), 1)]
out['jade poke: tip height over the cog top cm @hit'] = round(float((tip[k, 1] - (tmj['poke']['cog_top_m'][1])) * 100), 1)
for hand in ('Right', 'Left'):
    P = rows('jade', 'palm_' + hand); err = np.linalg.norm(P[:, :3] - P[:, 13:16], axis=1) * 100; w = P[:, 12]
    tp = tmj['tripod']
    for nm, (a, b) in {'carry': (tp['pick'], tp['plant'] - 0.05), 'plant': (tp['plant'], tp['right_on_leg_to'] if hand == 'Right' else tp['left_on_leg_to'])}.items():
        mm = win(a, b) & (w > 0.98)
        if mm.any(): out[f'jade {hand} palm on the tripod leg, {nm} {a:.2f}-{b:.2f}: achieved-target cm min/med/max'] = st(err[mm])
# ---- Charlie: palm to the cap (put back on 95.82-96.16, spare-cap pull 105.0-105.3), to the plate (105.52), to the brim (tip 105.68)
P = rows('charlie', 'palm_Right'); err = np.linalg.norm(P[:, :3] - P[:, 13:16], axis=1) * 100; w = P[:, 12]
for nm, (a, b) in {'cap back on head 95.9-96.1': (95.9, 96.1), 'hand on cap (pull) 105.0-105.3': (105.0, 105.3), 'spare cap onto plate 105.45-105.58': (105.45, 105.58), 'tip brim 105.6-105.8': (105.6, 105.8)}.items():
    mm = win(a, b) & (w > 0.95)
    out[f'charlie palm achieved-target cm, {nm}'] = st(err[mm]) if mm.any() else 'no full-weight frames'
k = int(np.argmin(np.abs(T - 95.8))); v = (P[k + 1, :3] - P[k - 1, :3]) / (T[k + 1] - T[k - 1])
out['charlie catch 95.8: palm (world m), speed m/s'] = [list(np.round(P[k, :3], 3)), round(float(np.linalg.norm(v)), 2)]
# ---- Max: plug tip -> jack at 101.28, rest palm over the strat top (Room 2 walk, the crossing)
P = rows('max', 'palm_Right'); k = int(np.argmin(np.abs(T - tmm['plug']['plug_t'])))
tipm = P[k, :3] + P[k, 3:6] * 0.09
out['max plug tip -> amp jack cm @101.28'] = round(float(np.linalg.norm(tipm - np.array(tmm['plug']['jack_m'])) * 100), 1)
D = json.load(open(B + '.pose.json')); M = D['characters']['max']; G = D['props']['guitar_max']
Pj = np.array(M['pos'], float); tj = np.array(M['t'], float); ji = {n: i for i, n in enumerate(M['joints'])}
gp = G['points']; gn = gp['names']; GP = np.array(gp['pos'], float)
def gpt(n): return GP[:, gn.index(n)]
o, xt, yt, zt = gpt('g_origin'), gpt('g_xtip'), gpt('g_ytip'), gpt('g_ztip')
X = xt - o; Y = yt - o; Z = zt - o
for V in (X, Y, Z): V /= np.linalg.norm(V, axis=1)[:, None]
palm = Pj[:, ji['RightHand']] * 0.45 + Pj[:, ji['RightHandMiddle1']] * 0.55; d = palm - o
L = np.stack([np.sum(d * X, 1), np.sum(d * Y, 1), np.sum(d * Z, 1)], 1); Bs = G['guitar_shape']['body']
inside = ((L[:, 0] - Bs['cx']) / Bs['a']) ** 2 + (L[:, 1] / Bs['b']) ** 2 <= 1.0
for nm, (a, b) in {'room 2 walk / lift / hop 94.3-101.0': (94.3, 101.0), 'crossing 105.95-107.1': (105.95, 107.1)}.items():
    mm = (tj >= a) & (tj < b)
    if mm.any(): out[f'max rest palm over the strat top cm ({nm})'] = {'min/med/max': st((L[mm, 2] - Bs['z1']) * 100), 'inside_outline_pct': round(float(inside[mm].mean() * 100), 1)}
gnk = gpt('grip_neck'); dn = np.linalg.norm(Pj[:, ji['LeftHand']] * 0.45 + Pj[:, ji['LeftHandMiddle1']] * 0.55 - gnk, axis=1) * 100
mm = (tj >= 94.3) & (tj < 107.1)
out['max fret palm -> grip_neck cm 94.3-107.1'] = st(dn[mm])
print(json.dumps(out, indent=1))
