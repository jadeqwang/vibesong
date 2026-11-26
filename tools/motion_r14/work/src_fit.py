# motion_r14: implied g of airborne phases in the SOURCE chain (raw GVHMR take, composite take, extracted rig clip, UAL control)
import json, sys, numpy as np
from pathlib import Path
E = Path('/home/jade/Documents/vibesong/engine'); OUT = E / 'out/dev/motion_r14'; res = {}

def fit(t, y):
    c = np.polyfit(t, y, 2); r = y - np.polyval(c, t); return -2 * c[0], c, float(np.sqrt(np.mean(r ** 2)))

def air_runs(cR, cL, minlen=3):
    a = np.logical_and(~np.array(cR, bool), ~np.array(cL, bool)); runs = []; i = 0
    while i < len(a):
        if a[i]:
            j = i
            while j < len(a) and a[j]: j += 1
            if j - i >= minlen: runs.append((i, j - 1))
            i = j
        else: i += 1
    return runs

# 1) raw GVHMR D take (metres, stub SMPL-H neutral skeleton)
for tk in ['D/take_1.json', 'F/take_1.json']:
    J = json.load(open(E / 'out/dev/mocap_r12/takes' / tk)); P = np.array(J['P']); N = J['names']; fps = J['fps']; R = np.array(J['rest'])
    H = R[N.index('Head'), 1] - R[N.index('L_Foot'), 1] + 0.22   # head joint -> crown ~0.22 m (stub height)
    runs = air_runs(J['contact']['R']['flag'], J['contact']['L']['flag'])
    for (a, b) in runs:
        t = np.arange(a, b + 1) / fps; y = P[a:b + 1, 0, 1]; g, c, rms = fit(t, y)
        # also use the lowest-foot clearance as a sanity check of "airborne"
        low = np.minimum(P[a:b + 1, N.index('L_Foot'), 1], P[a:b + 1, N.index('R_Foot'), 1])
        k = f'{tk} air {a/fps:.2f}-{b/fps:.2f}'
        res[k] = dict(frames=[a, b], hang_s=(b - a + 1) / fps, g_m=g, g_scaled_1p6=g * 1.6 / H, stub_height_m=H, rms_m=rms, pel_rise_m=float(y.max() - y[0]), foot_clear_max_m=float(low.max() - low.min()))
        print(k, {kk: (round(v, 3) if isinstance(v, float) else v) for kk, v in res[k].items()})
    # tighter window: frames where both feet > 6 cm above their contact level
    if tk.startswith('D'):
        low = np.minimum(P[:, N.index('L_Foot'), 1], P[:, N.index('R_Foot'), 1]); fl = np.median(low[:20])
        sel = np.where(low > fl + 0.08)[0]; sel = sel[(sel > 20) & (sel < 50)]
        t = sel / fps; y = P[sel, 0, 1]; g, c, rms = fit(t, y)
        res['D tight (both feet >8cm up)'] = dict(frames=[int(sel[0]), int(sel[-1])], g_m=g, g_scaled_1p6=g * 1.6 / H, rms_m=rms)
        print('D tight', sel[0], sel[-1], round(g, 2), round(g * 1.6 / H, 2), round(rms, 4))
        np.save(OUT / 'work/src_D_pel.npy', np.c_[np.arange(len(P)) / fps, P[:, 0, 1], low])

# 2) composite take jade.json (compose.py output, after the x1.35 'fast' + cross-fades)
J = json.load(open(E / 'out/dev/walk_mix/takes/jade.json')); P = np.array(J['P']); N = J['names']; fps = J['fps']
low = np.minimum(P[:, N.index('L_Foot'), 1], P[:, N.index('R_Foot'), 1])
for (a, b) in air_runs(J['contact']['R']['flag'], J['contact']['L']['flag']):
    t = np.arange(a, b + 1) / fps; y = P[a:b + 1, 0, 1]; g, c, rms = fit(t, y)
    k = f'jade.json air {a/fps:.2f}-{b/fps:.2f}'; res[k] = dict(frames=[a, b], g_m=g, g_scaled_1p6=g * 1.6 / 1.73, rms_m=rms); print(k, round(g, 2), round(rms, 4))
np.save(OUT / 'work/src_jadecomp_pel.npy', np.c_[np.arange(len(P)) / fps, P[:, 0, 1], low])

# 3) extracted rig clip mx_jade (design units; root dy after contact re-solve + gauss sigma 1) and K
R = json.load(open(E / 'assets/mocap/mocapMix/mix_rig.json')); K = R['meta']['designPerMetre']; c = R['clips']['mx_jade']; F = np.array(c['frames']); fps = c['fps']
dy = F[:, 45]; cR, cL = F[:, 49], F[:, 50]
for (a, b) in air_runs(cR, cL):
    t = np.arange(a, b + 1) / fps; g, cc, rms = fit(t, dy[a:b + 1])
    k = f'mix_rig mx_jade air {a/fps:.2f}-{b/fps:.2f}'; res[k] = dict(frames=[a, b], g_design=g, g_m_legscale=g / K, K=K, rms=rms); print(k, 'g', round(g, 1), 'du/s2 =', round(g / K, 2), 'm/s2 (leg scale)')
np.save(OUT / 'work/src_rig_dy.npy', np.c_[np.arange(len(F)) / fps, dy, cR, cL])

# 4) UAL control: run (Sprint_Loop, 30 fps) flight phases + jump clips, design units, K_ual
U = json.load(open(E / 'assets/mocap/ual/ual_rig.json')); Ku = U['meta']['designPerMetre']
for nm in ['run', 'jog']:
    c = U['clips'][nm]; F = np.array(c['frames']); n = c['n']; fps = (n - 1) / c['dur'] if not c['loop'] else n / c['dur']
    dy = F[:, 45]; cR, cL = F[:, 49], F[:, 50]
    for (a, b) in air_runs(cR, cL, 3):
        t = np.arange(a, b + 1) / fps; g, cc, rms = fit(t, dy[a:b + 1])
        k = f'UAL {nm} air {a}-{b} ({(b-a+1)/fps:.3f}s)'; res[k] = dict(g_design=g, g_m=g / Ku, rms=rms, fps=fps); print(k, 'g', round(g / Ku, 2), 'm/s2 rms', round(rms, 3))
json.dump(res, open(OUT / 'src_fit.json', 'w'), indent=1)

# 5) COM (de Leva segment fractions) for the raw D / F takes: the pelvis is not the COM in a tuck (legs fold up)
def com(P, N):
    j = lambda n: P[:, N.index(n)]
    S = [(0.081, j('Head') * 0.6 + j('Neck') * 0.4), (0.497, (j('Pelvis') + j('Spine1') + j('Spine2') + j('Spine3') + j('Neck')) / 5)]
    for s in ['L', 'R']:
        S += [(0.028, 0.56 * j(s + '_Shoulder') + 0.44 * j(s + '_Elbow')), (0.016, 0.55 * j(s + '_Elbow') + 0.45 * j(s + '_Wrist')), (0.006, j(s + '_Wrist')),
              (0.10, 0.57 * j(s + '_Hip') + 0.43 * j(s + '_Knee')), (0.0465, 0.56 * j(s + '_Knee') + 0.44 * j(s + '_Ankle')), (0.0145, 0.5 * j(s + '_Ankle') + 0.5 * j(s + '_Foot'))]
    m = sum(w for w, _ in S); return sum(w * p for w, p in S) / m
for tk, wins in [('D/take_1.json', [(29, 40), (30, 38)]), ('F/take_1.json', [(68, 79)])]:
    J = json.load(open(E / 'out/dev/mocap_r12/takes' / tk)); P = np.array(J['P']); N = J['names']; fps = J['fps']; C = com(P, N)
    for a, b in wins:
        t = np.arange(a, b + 1) / fps; g, c, rms = fit(t, C[a:b + 1, 1]); k = f'{tk} COM {a}-{b}'
        res[k] = dict(g_m=g, g_scaled_1p6=g * 1.6 / 1.746, rms_m=rms); print(k, 'COM g', round(g, 2), 'scaled', round(g * 1.6 / 1.746, 2), 'rms', round(rms, 4))
    if tk.startswith('D'): np.save(OUT / 'work/src_D_com.npy', np.c_[np.arange(len(P)) / fps, C[:, 1]])
json.dump(res, open(OUT / 'src_fit.json', 'w'), indent=1)
