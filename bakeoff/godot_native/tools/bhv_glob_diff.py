#!/usr/bin/env python3
"""Camera + frame-globals parity of the native look behaviour (builders/act3/look_bhv.gd) vs the oracle recording.
  bhv_glob_diff.py <tag> [--world ../godot_look/world] [--json out]
Needs out/bhv/<tag>.json (bhv_dump.gd, frame times) and out/bhv/<tag>_sub.json (--sub 1: every motion-blur sub-frame).
CAMERA (sub dump S.cam vs frames.json calls[k].log k=='sub' mode=='sub' cam): position err (engine u), view-direction /
up-vector angle err (deg), fov / near / far abs err; also vs the k=='final' records (the camera the glob snapshot was taken with).
GLOB (frame dump S.glob vs tracks.json glob[f]): per leaf key max abs err over the 150 frames; LIGHTS: per uuid and field."""
import json, os, sys, argparse
import numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('tag'); ap.add_argument('--world', default='../godot_look/world'); ap.add_argument('--json')
a = ap.parse_args()
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W = os.path.normpath(os.path.join(root, a.world))
D = json.load(open(os.path.join(root, 'out/bhv', a.tag + '.json'))); DS = json.load(open(os.path.join(root, 'out/bhv', a.tag + '_sub.json')))
T = json.load(open(os.path.join(W, 'tracks.json'))); F = json.load(open(os.path.join(W, 'frames.json')))

def qrot(q, v):
    x, y, z, w = q; u = np.array([x, y, z]); v = np.array(v, float)
    return v + 2 * np.cross(u, np.cross(u, v) + w * v)
def ang(a, b): return float(np.degrees(np.arccos(np.clip(np.dot(a, b) / np.linalg.norm(a) / np.linalg.norm(b), -1, 1))))

out = {}
# ---- camera at every sub-frame
subs = [x for c in F['calls'] for x in c['log'] if x['k'] == 'sub' and x['mode'] == 'sub']
assert len(subs) == len(DS['frames']), (len(subs), len(DS['frames']))
def camerr(pairs):
    e = {'p': 0.0, 'dir_deg': 0.0, 'up_deg': 0.0, 'fov': 0.0, 'near': 0.0, 'far': 0.0}; wt = {}
    for t, o, n in pairs:
        if not n: e['missing'] = e.get('missing', 0) + 1; continue
        cand = {'p': float(np.max(np.abs(np.array(n['p']) - np.array(o['p'])))),
                'dir_deg': ang(qrot(n['q'], [0, 0, -1]), qrot(o['q'], [0, 0, -1])), 'up_deg': ang(qrot(n['q'], [0, 1, 0]), qrot(o['q'], [0, 1, 0])),
                'fov': abs(n['fov'] - o['fov']), 'near': abs(n['near'] - o['near']), 'far': abs(n['far'] - o['far'])}
        for k, v in cand.items():
            if v > e[k]: e[k] = v; wt[k] = round(t, 4)
    return e, wt
e, wt = camerr([(s['t'], s['cam'], fr.get('cam')) for s, fr in zip(subs, DS['frames'])])
print(f"CAMERA vs frames.json sub-frames ({len(subs)}): " + ', '.join(f"{k} {v:.3g} (t {wt.get(k, '-')})" for k, v in e.items()))
# split before / after the whip end
for lo, hi, nm in [(0, 82.31, 'rig <82.31'), (82.31, 86.385, 'cam44 82.31-86.385'), (86.385, 99, '>=86.385 (act3.drop scene: outside act3.turn, not ported)')]:
    e2, _ = camerr([(s['t'], s['cam'], fr.get('cam')) for s, fr in zip(subs, DS['frames']) if lo <= s['t'] < hi])
    print(f"   {nm}: " + ', '.join(f"{k} {v:.3g}" for k, v in e2.items()))
out['cam_sub'] = e
fins = []
for c in F['calls']:
    fx = [x for x in c['log'] if x['k'] == 'final']
    if fx: fins.append(fx[0])
fb = {round(o['t'], 6): o for o in fins}
ef, _ = camerr([(fr['t'], fb[round(fr['t'], 6)]['cam'], fr.get('cam')) for fr in D['frames'] if round(fr['t'], 6) in fb])
print("CAMERA vs frames.json final records (frame times): " + ', '.join(f"{k} {v:.3g}" for k, v in ef.items()))
out['cam_final'] = ef

# ---- glob leaves
def leaves(d, p=''):
    for k, v in d.items():
        if isinstance(v, dict): yield from leaves(v, p + k + '.')
        else: yield p + k, v
def get(d, path):
    for k in path.split('.'):
        if not isinstance(d, dict) or k not in d: return None
        d = d[k]
    return d
rows = {}
for f, (g, fr) in enumerate(zip(T['glob'], D['frames'])):
    ng = fr.get('glob') or {}
    for k, v in leaves(g):
        n = get(ng, k)
        if n is None: rows.setdefault(k, [None, 0])[1] += 1; continue
        try: d = float(np.max(np.abs(np.array(n, float).ravel() - np.array(v, float).ravel()))) if v is not None else 0.0
        except Exception: d = float('nan')
        r = rows.setdefault(k, [0.0, 0]); r[0] = max(r[0] or 0.0, d)
print("GLOB key: max abs err (missing frames)")
for k, (e1, miss) in rows.items(): print(f"  {k:24s} {('%.3g' % e1) if e1 is not None else '-':>10s}" + (f"  missing {miss}" if miss else ''))
out['glob'] = rows
# ---- lights
lr = {}
for u, L in T['lights'].items():
    r = {}
    for f, fr in enumerate(D['frames']):
        n = (fr.get('glob') or {}).get('lights', {}).get(u)
        if not n: r['missing'] = r.get('missing', 0) + 1; continue
        o = dict(L['l'][f]); o['m'] = L['m'][f]
        for k in ['i', 'c', 'g', 'tg', 'm']:
            if o.get(k) is None or n.get(k) is None: r.setdefault(k, 0.0 if o.get(k) is None and n.get(k) is None else float('nan')); continue
            r[k] = max(r.get(k, 0.0), float(np.max(np.abs(np.array(n[k], float).ravel() - np.array(o[k], float).ravel()))))
    lr[u] = r
    print(f"  light {u[:8]}: " + ', '.join(f"{k} {v:.3g}" for k, v in r.items()))
out['lights'] = lr
if a.json: json.dump(out, open(a.json, 'w'), indent=1)
