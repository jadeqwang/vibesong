# Gait diagnostics on a playthru-take-v1 (joint world positions P[t][j] in metres, y up).
#   diag.py TAKE [--from T --to T] -> per-window table: pelvis speed, strikes (contact rises), stride, cadence, slide in contact,
#   pelvis height / leg length, knee flex, trunk lean, pelvis-thorax yaw counter-rotation, arm swing vs leg phase, COM over support.
import json, sys, argparse, numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('take'); ap.add_argument('--from', dest='t0', type=float, default=-1e9)
ap.add_argument('--to', dest='t1', type=float, default=1e9); ap.add_argument('--json'); a = ap.parse_args()
T = json.load(open(a.take)); N = T['names']; J = {n: i for i, n in enumerate(N)}; P = np.array(T['P'], float); fps = T['fps']
t = T['t0'] + np.arange(len(P)) / fps; m = (t >= a.t0) & (t <= a.t1); P = P[m]; t = t[m]
def j(n): return P[:, J[n]]
leg = np.median(np.linalg.norm(j('L_Hip') - j('L_Knee'), axis=1) + np.linalg.norm(j('L_Knee') - j('L_Ankle'), axis=1))
pel = j('Pelvis'); v = np.gradient(pel[:, [0, 2]], axis=0) * fps; sp = np.linalg.norm(v, axis=1)
# contacts: from the take's flags if present (time-aligned), else from foot height + speed
out = {'leg_m': round(float(leg), 3)}
fl = {}
for s in 'LR':
    f = j(f'{s}_Foot'); a_ = j(f'{s}_Ankle'); fv = np.linalg.norm(np.gradient(f, axis=0) * fps, axis=1)
    fy = f[:, 1] - np.percentile(f[:, 1], 5)
    c = (fy < 0.04) & (fv < 0.6)
    if 'contact' in T and s in T['contact'] and T['contact'][s].get('flag'):
        c = np.array(T['contact'][s]['flag'], bool)[m]
    fl[s] = c
    strikes = [i for i in range(1, len(c)) if c[i] and not c[i - 1]]
    slide = [] ; i = 0
    while i < len(c):
        if c[i]:
            k = i
            while k < len(c) and c[k]: k += 1
            seg = f[i:k, [0, 2]]
            if k - i > 3: slide.append(float(np.max(np.linalg.norm(seg - seg[0], axis=1))))
            i = k
        else: i += 1
    out[s] = {'strikes_t': [round(float(t[i]), 3) for i in strikes], 'slide_max_cm': round(100 * max(slide), 1) if slide else 0,
              'step_lengths_m': []}
    out[s]['_pos'] = [f[i, [0, 2]] for i in strikes]
allst = sorted([(tt, s, p) for s in 'LR' for tt, p in zip(out[s]['strikes_t'], out[s]['_pos'])])
steps = [(allst[i][0], float(np.linalg.norm(allst[i][2] - allst[i - 1][2])), allst[i][0] - allst[i - 1][0]) for i in range(1, len(allst)) if allst[i][1] != allst[i - 1][1]]
for s in 'LR': del out[s]['_pos']
out['steps'] = [{'t': round(a_, 3), 'len_m': round(b, 3), 'dt_s': round(c, 3), 'spm': round(60 / c, 0) if c > 0 else None} for a_, b, c in steps]
# posture
kneeL = np.degrees(np.arccos(np.clip(np.sum((j('L_Hip') - j('L_Knee')) * (j('L_Ankle') - j('L_Knee')), 1) / np.linalg.norm(j('L_Hip') - j('L_Knee'), axis=1) / np.linalg.norm(j('L_Ankle') - j('L_Knee'), axis=1), -1, 1)))
kneeR = np.degrees(np.arccos(np.clip(np.sum((j('R_Hip') - j('R_Knee')) * (j('R_Ankle') - j('R_Knee')), 1) / np.linalg.norm(j('R_Hip') - j('R_Knee'), axis=1) / np.linalg.norm(j('R_Ankle') - j('R_Knee'), axis=1), -1, 1)))
gnd = min(np.percentile(j('L_Foot')[:, 1], 5), np.percentile(j('R_Foot')[:, 1], 5))
trunk = j('Neck') - pel; lean = np.degrees(np.arctan2(np.linalg.norm(trunk[:, [0, 2]], axis=1), trunk[:, 1]))
def yaw(a_, b_): d = b_ - a_; return np.degrees(np.arctan2(d[:, 0], d[:, 2]))
py = yaw(j('R_Hip'), j('L_Hip')); sy = yaw(j('R_Shoulder'), j('L_Shoulder')); tw = (sy - py + 180) % 360 - 180
head_fwd = j('Head') - j('Neck')
# arm swing vs leg: L wrist fore-aft vs R ankle fore-aft relative to pelvis, along the travel direction
dirn = v / np.maximum(sp[:, None], 1e-6); dirn[sp < 0.2] = np.nan
def fa(n): r = j(n)[:, [0, 2]] - pel[:, [0, 2]]; return np.sum(r * dirn, 1)
ok = ~np.isnan(dirn[:, 0])
corr = float(np.corrcoef(fa('L_Wrist')[ok], fa('R_Ankle')[ok])[0, 1]) if ok.sum() > 20 else None
# COM over support: horizontal distance pelvis -> nearest planted foot (or between both)
sup = []
for i in range(len(P)):
    fs = [j(f'{s}_Foot')[i, [0, 2]] for s in 'LR' if fl[s][i]]
    if fs: sup.append(float(np.min([np.linalg.norm(pel[i, [0, 2]] - f) for f in fs]) if len(fs) == 1 else np.linalg.norm(pel[i, [0, 2]] - np.mean(fs, 0))))
acc = np.gradient(sp) * fps
out.update({'t': [round(float(t[0]), 3), round(float(t[-1]), 3)], 'pelvis_speed_mps': {'mean': round(float(sp.mean()), 2), 'max': round(float(sp.max()), 2), 'p10': round(float(np.percentile(sp, 10)), 2)},
  'travel_m': round(float(np.linalg.norm(pel[-1, [0, 2]] - pel[0, [0, 2]])), 2), 'path_m': round(float(np.sum(np.linalg.norm(np.diff(pel[:, [0, 2]], axis=0), axis=1))), 2),
  'accel_max_mps2': round(float(np.abs(acc).max()), 1),
  'pelvis_h_over_leg': {'mean': round(float(np.mean(pel[:, 1] - gnd) / leg), 2), 'min': round(float(np.min(pel[:, 1] - gnd) / leg), 2)},
  'knee_flex_deg': {'L_mean': round(float(180 - kneeL.mean()), 0), 'R_mean': round(float(180 - kneeR.mean()), 0), 'stance_min': round(float(180 - max(kneeL.max(), kneeR.max())), 0)},
  'trunk_lean_deg': {'mean': round(float(lean.mean()), 1), 'range': round(float(np.ptp(lean)), 1)},
  'thorax_pelvis_twist_deg': {'range': round(float(np.ptp(tw)), 1), 'std': round(float(np.std(tw)), 1)},
  'armL_vs_legR_corr': None if corr is None else round(corr, 2),
  'wrist_fa_range_m': {'L': round(float(np.ptp(fa('L_Wrist')[ok])), 2) if ok.sum() else None, 'R': round(float(np.ptp(fa('R_Wrist')[ok])), 2) if ok.sum() else None},
  'com_off_support_cm': {'mean': round(100 * float(np.mean(sup)), 1) if sup else None, 'p90': round(100 * float(np.percentile(sup, 90)), 1) if sup else None},
  'airborne_frac': round(float(np.mean(~fl['L'] & ~fl['R'])), 2)})
if a.json: json.dump(out, open(a.json, 'w'), indent=1)
print(json.dumps(out, indent=None, default=str))
