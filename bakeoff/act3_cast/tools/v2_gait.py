# act3 smooth cast: "treadmill" check of the interim engine-dump takes (coordinator, after motion_natural_drop.md found the dumped legs
# jog while the hips barely travel). Per hero and locomotion bout (strikes = contact starts of either foot, gaps < 0.7 s): cadence
# (steps/min), root (pelvis) travel speed (m/s), step length (m), swing-foot peak speed / root speed; flags where the legs don't match
# the root. Reference: natural walks step 0.6-0.8 m at 95-120 spm (foot/root ~2-2.5), runs 1.0-1.6 m at 150-180 spm.
#   .venv/bin/python tools/v2_gait.py v2_room2 v2_roomB [--from 94.2333 --to 107.15]
import json, sys, os, numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
segs = [a for a in sys.argv[1:] if not a.startswith('--')]
rows = []
for seg in segs:
    for h in ('jade', 'max', 'charlie'):
        T = json.load(open(f'{R}/takes/{seg}_{h}.json')); fps = T['fps']; P = np.array(T['P']); n = len(P); t = T['t0'] + np.arange(n) / fps
        ix = {k: i for i, k in enumerate(T['names'])}; pel = P[:, ix['Pelvis'], :][:, [0, 2]]
        st = []
        for sd in 'LR':
            f = np.array(T['contact'][sd]['flag'], bool)
            for i in np.where(f[1:] & ~f[:-1])[0] + 1: st.append((t[i], sd, i))
        st.sort()
        bouts, cur = [], []
        for s in st:
            if cur and s[0] - cur[-1][0] > 0.7: bouts.append(cur); cur = []
            cur.append(s)
        if cur: bouts.append(cur)
        for b in bouts:
            if len(b) < 3: continue
            i0, i1 = b[0][2], b[-1][2]; dt = t[i1] - t[i0]
            travel = float(np.sum(np.linalg.norm(np.diff(pel[i0:i1 + 1], axis=0), axis=1)))
            cad = 60 * (len(b) - 1) / dt; spd = travel / dt; step = travel / (len(b) - 1)
            fs = max(float(np.max(np.linalg.norm(np.diff(P[i0:i1 + 1, ix[sd + '_Ankle'], :][:, [0, 2]], axis=0), axis=1)) * fps) for sd in 'LR')
            ratio = fs / max(spd, 0.05)
            exp = 0.0065 * cad - 0.05 if cad < 140 else 0.009 * cad - 0.4      # rough natural step length at that cadence (m)
            flag = ('TREADMILL' if step < 0.5 * exp else 'short' if step < 0.75 * exp else 'ok') if cad > 110 else 'ok'
            if ratio > 4.5 and flag == 'ok': flag = 'ok (foot-speed spikes)'
            rows.append([seg, h, round(t[i0], 2), round(t[i1], 2), len(b), round(cad), round(spd, 2), round(step, 2), round(exp, 2), round(ratio, 1), flag])
print('| seg | hero | t0 | t1 | strikes | cadence spm | root m/s | step m | natural step m | foot/root | flag |')
print('|---|---|---|---|---|---|---|---|---|---|---|')
for r in rows: print('| ' + ' | '.join(str(x) for x in r) + ' |')
