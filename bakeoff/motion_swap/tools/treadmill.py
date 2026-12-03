# motion swap QA: treadmill check on what Godot actually shows (a cast pose dump), per hero and locomotion bout.
# A foot is PLANTED when its lowest joint (Foot / ToeBase) moves < 0.3 m/s horizontally and sits within 4 cm of its local floor (the
# lowest it gets within +-0.6 s); a strike = the start of a planted run (>= 50 ms). Bouts = strikes < 0.8 s apart. Per bout: cadence
# (steps/min), root (Hips) travel speed, step length = travel / steps, and the step a natural gait has at that cadence (walk ~0.0065 *
# spm - 0.05, run ~0.009 * spm - 0.4 m). TREADMILL = step < 50 % of natural (legs cycle, hips stay), short = < 75 %.
#   .venv/bin/python bakeoff/motion_swap/tools/treadmill.py <pose.json> [from] [to] [--json out.json]
import json, sys, numpy as np
D = json.load(open(sys.argv[1])); a = float(sys.argv[2]) if len(sys.argv) > 2 and not sys.argv[2].startswith('--') else -1e9
b = float(sys.argv[3]) if len(sys.argv) > 3 and not sys.argv[3].startswith('--') else 1e9
rows = []
for h in ('jade', 'max', 'charlie'):
    C = D['characters'].get(h)
    if not C: continue
    t = np.array(C['t'], float); P = np.array(C['pos'], float); ji = {n: i for i, n in enumerate(C['joints'])}; dt = np.median(np.diff(t))
    m = (t >= a) & (t <= b); hip = P[:, ji['Hips']][:, [0, 2]]
    st = []
    for s in ('Left', 'Right'):
        lo = np.minimum(P[:, ji[s + 'Foot'], 1], P[:, ji[s + 'ToeBase'], 1]); xz = P[:, ji[s + 'ToeBase']][:, [0, 2]]
        v = np.r_[0, np.linalg.norm(np.diff(xz, axis=0), axis=1) / dt]; w = int(0.6 / dt)
        floor = np.array([lo[max(0, i - w): i + w + 1].min() for i in range(len(lo))])
        pl = (v < 0.3) & (lo - floor < 0.04)
        i = 0; last = None
        while i < len(pl):
            if pl[i]:
                j = i
                while j + 1 < len(pl) and pl[j + 1]: j += 1
                if (j - i) * dt >= 0.05 and m[i] and i > 0 and not (last is not None and t[i] - last < 0.15): st.append((t[i], s, i))
                if (j - i) * dt >= 0.05: last = t[j]   # a re-plant of the same foot < 0.3 s after it lifted (< 0.15 s) = heel-toe roll / settle, not a step
                i = j
            i += 1
    st.sort(); bouts, cur = [], []
    for x in st:
        if cur and x[0] - cur[-1][0] > 0.8: bouts.append(cur); cur = []
        cur.append(x)
    if cur: bouts.append(cur)
    for bo in bouts:
        if len(bo) < 3: continue
        i0, i1 = bo[0][2], bo[-1][2]; T = t[i1] - t[i0]; tr = float(np.sum(np.linalg.norm(np.diff(hip[i0:i1 + 1], axis=0), axis=1)))
        cad = 60 * (len(bo) - 1) / T; spd = tr / T; step = tr / (len(bo) - 1); exp = (0.0065 * cad - 0.05 if cad < 140 else 0.009 * cad - 0.4) * float(C.get('height_m', 1.75)) / 1.75   # scaled to the hero's height
        flag = ('TREADMILL' if step < 0.5 * exp else 'short' if step < 0.75 * exp else 'ok') if cad > 110 else 'ok (slow)'
        rows.append({'hero': h, 't0': round(float(t[i0]), 2), 't1': round(float(t[i1]), 2), 'strikes': len(bo), 'cadence_spm': round(cad), 'root_ms': round(spd, 2),
                     'step_m': round(step, 2), 'natural_step_m': round(exp, 2), 'flag': flag})
print('| hero | t0 | t1 | strikes | cadence spm | root m/s | step m | natural step m | flag |'); print('|---|---|---|---|---|---|---|---|---|')
for r in rows: print('| ' + ' | '.join(str(r[k]) for k in ('hero', 't0', 't1', 'strikes', 'cadence_spm', 'root_ms', 'step_m', 'natural_step_m', 'flag')) + ' |')
if '--json' in sys.argv: json.dump(rows, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1)
