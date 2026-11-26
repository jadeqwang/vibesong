# motion_r15 metrics on dump.mjs outputs (r14 eng_ana loaders): implied g, pelvis steps, foot speed in contact, crouch depth, landing time
import sys, json, numpy as np
sys.path.insert(0, '/home/jade/Documents/vibesong/engine/out/dev/motion_r14/work'); import eng_ana as E
from pathlib import Path
W = Path('/home/jade/Documents/vibesong/engine/out/dev/motion_r15/work'); E.W = W
UPM = E.UPM; CM = 100 / UPM
def _load(name):
    J = json.load(open(W / f'{name}.json')); S = [s for s in J['samples'] if not s.get('none')]
    keys = set(S[0]['J']); [keys.intersection_update(s['J']) for s in S]
    t = np.array([s['t'] for s in S]); D = {n: np.array([s['J'][n] for s in S]) for n in keys}
    sole = {sd: np.array([s['sole'][sd] for s in S]) for sd in 'RL'}
    return t, D, sole, np.array([s['top'] for s in S]), J['rate']
E.load = _load
def met(name):
    t, D, sole, top, rate = E.load(name); C = E.com(D); pel = D['legs'][:, 1]; dt = 1 / rate
    m0 = (t > 82.4) & (t < 86.4); gnd = min(np.percentile(sole['R'][m0], 3), np.percentile(sole['L'][m0], 3))
    r = {'name': name}
    # pelvis steps: per 30 fps frame (every rate/30 samples) and per sample (8 ms pops)
    k = int(round(rate / 30)); idx = np.where(m0)[0][::k]; py = pel[idx]; st = np.abs(np.diff(py)) * CM
    acc = np.abs(np.diff(py, 2)) * CM
    jump = (t[idx][1:] > 83.7) & (t[idx][1:] < 84.95)
    r['pel_step30_max_cm'] = float(st.max()); r['pel_step30_max_t'] = float(t[idx][1:][st.argmax()])
    r['pel_step30_walk_max_cm'] = float(st[~jump].max()) if (~jump).any() else None
    r['pel_dv30_max_cm'] = float(acc.max()); r['pel_dv30_max_t'] = float(t[idx][2:][acc.argmax()])   # change of per-frame step (jolt)
    d8 = np.diff(pel[m0]); r['pops_8ms_gt1.5u'] = [(round(float(t[m0][i]), 3), round(float(d8[i] * CM), 1)) for i in np.where(np.abs(d8) > 1.5)[0]]
    # foot speed in contact: sole within 1 u of the ground (the first / last 2 samples of each contact dropped); ankle and sole-centre speeds
    fs = {}
    for sd in 'RL':
        cm = sole[sd] < gnd + 1.0; cm &= m0; mm = cm.copy()
        for a, b in E.runs(cm, 1): mm[a:min(a + 3, b + 1)] = False; mm[max(a, b - 2):b + 1] = False
        sp = lambda A: np.r_[0, np.hypot(np.diff(A[:, 0]), np.diff(A[:, 2])) / dt] * CM
        v = np.minimum(sp(D['ankle' + sd]), sp(D['toe' + sd])) if 'toe' + sd in D else sp(D['ankle' + sd])   # the rolling foot's fixed point: heel (~ankle) or toe
        fs[sd] = v[mm]
    allv = np.concatenate([fs['R'], fs['L']])
    r['foot_contact_speed_cm_s'] = dict(med=float(np.median(allv)), p90=float(np.percentile(allv, 90)), max=float(allv.max()), n=int(len(allv)))
    # airborne: tight (both soles > 3.2 u) and full (> 1.0 u) in 83.5-84.9
    for lab, thr, mn in (('tight', 3.2, 0.08), ('full', 1.8, 0.1)):
        air = (sole['R'] > gnd + thr) & (sole['L'] > gnd + thr) & (t > 83.5) & (t < 84.9)
        rr = []
        for a, b in E.runs(air, int(mn * rate)):
            g, c, rms = E.fitg(t[a:b + 1], C[a:b + 1, 1]); gp, _, rmsp = E.fitg(t[a:b + 1], pel[a:b + 1])
            rr.append(dict(t0=round(float(t[a]), 3), t1=round(float(t[b]), 3), g_com=round(g / UPM, 2), g_pel=round(gp / UPM, 2)))
        r['air_' + lab] = rr
    full = r['air_full']
    if full and name.endswith('jade'):
        f = max(full, key=lambda q: q['t1'] - q['t0']); a, b = np.searchsorted(t, f['t0']), np.searchsorted(t, f['t1'])
        apex = pel[a:b + 1].max(); pre = (t > f['t0'] - 0.6) & (t < f['t0']); post = (t > f['t1']) & (t < f['t1'] + 0.3)
        r['takeoff'] = f['t0']; r['landing'] = f['t1']; r['landing_vs_bar_s'] = round(f['t1'] - 84.352, 3)
        r['crouch_depth_cm'] = round(float((apex - pel[pre].min()) * CM), 1); r['apex_rise_cm'] = round(float((apex - pel[a]) * CM), 1)
        r['landing_absorb_cm'] = round(float((pel[b] - pel[post].min()) * CM), 1)
    return r
if __name__ == '__main__':
    out = {}
    for n in sys.argv[1:]: out[n] = met(n); print(json.dumps(out[n]))
    json.dump(out, open(W.parent / 'metrics.json', 'w'), indent=1)
