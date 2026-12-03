# (db) copy of tools/v2_feet.py reading the timemaps of CAST=<cast dir> (default cast/)
# act3 smooth cast: feet QA on VARIABLE ground (playthru qa/run.py's feet check assumes one flat ground_y = 0 and finds no contacts on
# the verse-2 terrain: mesa 0.225 m, terrace 0.99 m, Max's lift). Uses the cast's own per-foot ground track + contact runs (timemap):
#   slide = horizontal travel of the planted foot (lowest of Foot / ToeBase joints) inside each contact run (first/last 25 ms trimmed),
#   sink / hover = (lowest foot joint - ground track) minus the hero's median over all contact frames (its sole-to-joint height).
#   .venv/bin/python tools/v2_feet.py ../godot_native/out/act3_cast/<tag>.pose.json [from] [to]
import json, sys, os, numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(sys.argv[1])); a = float(sys.argv[2]) if len(sys.argv) > 2 else 94.2333; b = float(sys.argv[3]) if len(sys.argv) > 3 else 107.15
print('| hero | worst slide cm (t) | slides > 2 cm | sink worst cm (t) | hover worst cm (t) |'); print('|---|---|---|---|---|')
for h in ('jade', 'max', 'charlie'):
    C = D['characters'][h]; P = np.array(C['pos'], float); t = np.array(C['t'], float); ji = {n: i for i, n in enumerate(C['joints'])}
    tm = json.load(open(f'{R}/{os.environ.get("CAST", "cast")}/tm_drop_{h}.json')); g = tm['ground_track']; gt = g['t0'] + np.arange(len(g['L'])) / g['rate']
    res = {'slide': (0, 0), 'n': 0, 'sink': (0, 0), 'hover': (0, 0)}; offs = []; per = []
    for side, s in (('left', 'Left'), ('right', 'Right')):
        foot = np.minimum(P[:, ji[s + 'Foot'], 1], P[:, ji[s + 'ToeBase'], 1]); xz = P[:, ji[s + 'Foot']][:, [0, 2]]
        gr = np.interp(t, gt, g['L' if side == 'left' else 'R'])
        for c0, c1 in tm['contacts'][side]:
            m = (t >= max(c0 + 0.025, a)) & (t <= min(c1 - 0.025, b))
            if m.sum() < 3: continue
            sl = float(np.max(np.linalg.norm(xz[m] - xz[m][0], axis=1)) * 100)
            per.append((sl, float(t[m][0])))
            offs.append((foot[m] - gr[m], t[m]))
    if not per: print(f'| {h} | no contacts |'); continue
    w = max(per); n2 = sum(1 for p in per if p[0] > 2.0)
    allo = np.concatenate([o for o, _ in offs]); allt = np.concatenate([tt for _, tt in offs]); ok = np.isfinite(allo); allo, allt = allo[ok], allt[ok]; med = np.median(allo); dev = (allo - med) * 100
    i1 = int(np.argmin(dev)); i2 = int(np.argmax(dev))
    print(f'| {h} | {w[0]:.1f} ({w[1]:.2f}) | {n2} of {len(per)} | {dev[i1]:.1f} ({allt[i1]:.2f}) | {dev[i2]:.1f} ({allt[i2]:.2f}) |')
