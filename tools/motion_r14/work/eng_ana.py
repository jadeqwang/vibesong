# motion_r14: metrics on the engine's evaluated poses (dump.mjs output): airborne g, contact foot slip, pelvis accel w/o support
import json, sys, numpy as np
from pathlib import Path
W = Path('/home/jade/Documents/vibesong/engine/out/dev/motion_r14/work')
UPM = 71.0 / 1.6   # world u per metre if Jade (crown ~71 u) is 1.6 m
def load(name):
    J = json.load(open(W / f'{name}.json')); S = [s for s in J['samples'] if not s.get('none')]
    t = np.array([s['t'] for s in S]); g = lambda n: np.array([s['J'][n] for s in S])
    sole = {sd: np.array([s['sole'][sd] for s in S]) for sd in 'RL'}
    jn = S[0]['J'].keys(); D = {n: g(n) for n in jn}
    return t, D, sole, np.array([s['top'] for s in S]), J['rate']
def com(D):
    j = lambda n: D[n]; body = (j('legs') + j('body') + (j('chest') if 'chest' in D else j('body')) + j('head') * 0.0) / 3
    S = [(0.081, j('head')), (0.497, 0.5 * j('legs') + 0.5 * (j('chest') if 'chest' in D else j('body')))]
    for s in 'LR':
        S += [(0.028, 0.5 * j('shoulder' + s) + 0.5 * j('elbow' + s)), (0.016, 0.5 * j('elbow' + s) + 0.5 * j('hand' + s)), (0.006, j('hand' + s)),
              (0.10, 0.57 * j('hip' + s) + 0.43 * j('knee' + s)), (0.0465, 0.56 * j('knee' + s) + 0.44 * j('ankle' + s)), (0.0145, 0.5 * j('ankle' + s) + 0.5 * j('toe' + s))]
    return sum(w * p for w, p in S) / sum(w for w, _ in S)
def runs(mask, minlen):
    out = []; i = 0
    while i < len(mask):
        if mask[i]:
            j = i
            while j < len(mask) and mask[j]: j += 1
            if j - i >= minlen: out.append((i, j - 1))
            i = j
        else: i += 1
    return out
def fitg(t, y): c = np.polyfit(t, y, 2); return -2 * c[0], c, float(np.sqrt(np.mean((y - np.polyval(c, t)) ** 2)))
def analyse(name, thr=1.0):
    t, D, sole, top, rate = load(name); C = com(D); pel = D['legs']; dt = 1 / rate
    gnd = min(np.percentile(sole['R'], 3), np.percentile(sole['L'], 3))
    cR = sole['R'] < gnd + thr; cL = sole['L'] < gnd + thr; air = ~cR & ~cL
    res = {'name': name, 'ground': float(gnd), 'crown_med': float(np.median(top)), 'air': []}
    for a, b in runs(air, int(0.12 * rate)):
        g, c, rms = fitg(t[a:b + 1], C[a:b + 1, 1]); gp, _, rmsp = fitg(t[a:b + 1], pel[a:b + 1, 1])
        # horizontal COM accel during flight (should be 0): fit quadratic to x,z
        ax = [abs(2 * np.polyfit(t[a:b + 1], C[a:b + 1, k], 2)[0]) for k in (0, 2)]
        res['air'].append(dict(t0=float(t[a]), t1=float(t[b]), hang=float(t[b] - t[a] + dt), g_com_mps2=g / UPM, g_pel_mps2=gp / UPM, rms_u=rms,
                               horiz_acc_mps2=float(np.hypot(*ax) / UPM), rise_com_m=float((C[a:b + 1, 1].max() - C[a, 1]) / UPM)))
    # contact foot slip: horizontal ankle speed while that foot's sole is on the ground (exclude the first / last 2 samples of each contact)
    slip = {}
    for sd, cm in (('R', cR), ('L', cL)):
        A = D['ankle' + sd]; v = np.r_[0, np.hypot(np.diff(A[:, 0]), np.diff(A[:, 2])) / dt] / UPM
        m = cm.copy(); 
        for a, b in runs(cm, 1): m[a:min(a + 3, b + 1)] = False; m[max(a, b - 2):b + 1] = False
        slip[sd] = v[m]
        res['slip_' + sd] = dict(med=float(np.median(v[m])) if m.any() else None, p90=float(np.percentile(v[m], 90)) if m.any() else None, n=int(m.sum()))
    # COM / pelvis horizontal accel and speed
    v = np.gradient(C[:, [0, 2]], dt, axis=0); acc = np.gradient(v, dt, axis=0); ah = np.hypot(acc[:, 0], acc[:, 1]) / UPM
    k = int(rate / 24)   # smooth to 24 fps scale before differentiating
    res['com_hacc_air_p50'] = float(np.median(ah[air])) if air.any() else None
    res['com_hacc_contact_p50'] = float(np.median(ah[~air]))
    res['root_speed_mps'] = float(np.median(np.hypot(v[:, 0], v[:, 1])) / UPM)
    np.savez(W / f'{name}_ana.npz', t=t, C=C, pel=pel, soleR=sole['R'], soleL=sole['L'], cR=cR, cL=cL, ankR=D['ankleR'], ankL=D['ankleL'], gnd=gnd)
    return res
if __name__ == '__main__':
    out = {}
    for n in sys.argv[1:]:
        r = analyse(n); out[n] = r; print(json.dumps(r, indent=None, default=float)[:1500])
    json.dump(out, open(W.parent / 'eng_metrics.json', 'w'), indent=1, default=float)
