#!/usr/bin/env python3
"""Upper-body "carriage" layer: put the trunk / neck / head / collar motion of a SOURCE take (any SMPL-22 take: HY-Motion via
hymo2take.py, GVHMR video mocap via post_smpl.py, BVH via make_take.py) onto a BASE take (e.g. walk_weight's real-walk
take_<hero>_walkreal.json), keeping the base's legs, pelvis, root path, contacts and arms (the engine's guitar layer IKs the arms).
Output = same take format -> retarget.py / retarget_ww.py -> glb. Checkpoint: engine/checkpoints/carriage.md.

    python -I carriage_layer.py --base B.json --src S.json --out O.json [--win 0:8] [--mode osc|full] [--gain 1.0]
        [--joints Spine1,Spine2,Spine3,Neck,Head,L_Collar,R_Collar] [--jgain Head=0.7,...] [--hp 0] [--post 0.0]
        [--sync steps|uniform] [--src-mirror] [--lean 0] [--head-down 0]

Method (per carriage joint j, LOCAL rotations = parent^-1 . global, so the layer rides the base pelvis):
  sync   steps: heel strikes (Zeni: ankle most forward of the pelvis along travel) detected on base and source; the source clock is
         warped (monotone cubic) so its strikes land on the base strikes with the same foot -> the upper body's step bounce / sway
         stays in phase with the base legs. The pairing offset with the most even warp is chosen. uniform: linear stretch of --win.
  mode   osc : base MEAN local pose (keeps the guitar-tuned posture) x source DEVIATION from its own mean (x gain, x jgain).
         full: like osc, but the mean pose moves toward the source's mean by --post (0..1).  (rest frames: both T-pose = identity.)
  hp     >0: the source deviation is high-passed (minus its smoothed version over HP seconds): removes slow turns/drift, keeps bounce,
         sway, nods.
  lean / head-down: extra posture (deg, + = forward) on Spine2+Spine3 / Neck+Head about the body's left axis.
"""
import sys, json, argparse
import numpy as np
from scipy.spatial.transform import Rotation as Rot, Slerp
from scipy.ndimage import gaussian_filter1d

NAMES = ['Pelvis', 'L_Hip', 'R_Hip', 'Spine1', 'L_Knee', 'R_Knee', 'Spine2', 'L_Ankle', 'R_Ankle', 'Spine3', 'L_Foot', 'R_Foot', 'Neck',
         'L_Collar', 'R_Collar', 'Head', 'L_Shoulder', 'R_Shoulder', 'L_Elbow', 'R_Elbow', 'L_Wrist', 'R_Wrist']
PAR = [-1, 0, 0, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 9, 9, 12, 13, 14, 16, 17, 18, 19]
J = {n: i for i, n in enumerate(NAMES)}
MIRROR = {n: (n.replace('L_', 'R_') if n.startswith('L_') else n.replace('R_', 'L_') if n.startswith('R_') else n) for n in NAMES}


def load(p):
    d = json.load(open(p)); P = np.array(d['P'], float); Q = np.array(d['Q'], float); return d, P, Q


def heel_strikes(P, fps):
    """Zeni heel strikes: [(frame, 'L'|'R')] sorted"""
    H = gaussian_filter1d(P[:, 0], fps * 0.3, axis=0, mode='nearest'); v = np.gradient(H, axis=0); v[:, 1] = 0
    fw = v / np.maximum(np.linalg.norm(v, axis=1), 1e-9)[:, None]; w = max(2, int(0.15 * fps)); ev = []
    for s in 'LR':
        x = gaussian_filter1d(np.sum((P[:, J[s + '_Ankle']] - P[:, 0]) * fw, 1), max(1, fps / 30), mode='nearest')
        ev += [(i, s) for i in range(w, len(P) - w) if x[i] == x[i - w:i + w + 1].max() and x[i] > np.percentile(x, 60)]
    ev.sort(); out = []
    for e in ev:   # alternate feet only (drop doubles)
        if out and out[-1][1] == e[1]: continue
        out.append(e)
    return out


def pchip(xk, yk, x):
    from scipy.interpolate import PchipInterpolator
    f = PchipInterpolator(xk, yk, extrapolate=True); return f(x)


def local_rots(Q):
    G = Rot.from_quat(Q.reshape(-1, 4)).as_matrix().reshape(Q.shape[:-1] + (3, 3)); Lc = np.zeros_like(G)
    for j in range(22): Lc[:, j] = G[:, j] if PAR[j] < 0 else np.swapaxes(G[:, PAR[j]], -1, -2) @ G[:, j]
    return G, Lc


def qmean(R):  # (F,3,3) -> mean rotation (chordal L2)
    return Rot.from_matrix(R).mean().as_matrix()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', required=True); ap.add_argument('--src', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--win', default=None); ap.add_argument('--mode', default='osc', choices=['osc', 'full'])
    ap.add_argument('--gain', type=float, default=1.0); ap.add_argument('--jgain', default='')
    ap.add_argument('--joints', default='Spine1,Spine2,Spine3,Neck,Head,L_Collar,R_Collar')
    ap.add_argument('--hp', type=float, default=0.0); ap.add_argument('--post', type=float, default=0.0)
    ap.add_argument('--sync', default='steps', choices=['steps', 'uniform']); ap.add_argument('--src-mirror', action='store_true')
    ap.add_argument('--lean', type=float, default=0.0); ap.add_argument('--head-down', dest='head_down', type=float, default=0.0)
    ap.add_argument('--smooth', type=float, default=0.03, help='Gaussian sigma (s) on the resampled source deviation')
    ap.add_argument('--pitch-hp', dest='pitch_hp', type=float, default=0.0, help='high-pass (s) on the PITCH (local x, + = forward) part of the deviation only: drops slow look-down drifts, keeps step bob')
    ap.add_argument('--pitch-clamp', dest='pitch_clamp', type=float, default=None, help='soft cap (deg) on the forward pitch deviation per joint')
    ap.add_argument('--level', type=float, default=0.0, help='low-pass (s): cancel the base pelvis slow forward/back pitch drift at Spine1 (trunk stays level)')
    ap.add_argument('--tag', default='')
    a = ap.parse_args()
    bd, BP, BQ = load(a.base); sd, SP, SQ = load(a.src); bf, sf = float(bd['fps']), float(sd['fps'])
    if a.src_mirror:   # swap sides + mirror x (left-right) so e.g. a lefty / the other foot lead can be used
        SP = SP[:, [J[MIRROR[n]] for n in NAMES]] * [-1, 1, 1]; SQ = SQ[:, [J[MIRROR[n]] for n in NAMES]] * [1, -1, -1, 1]
    w0, w1 = (0, (len(SP) - 1) / sf) if not a.win else map(float, a.win.split(':'))
    tb = np.arange(len(BP)) / bf
    # ---- source clock: per base step interval, a source step interval of the same foot (concatenative; wraps around the source's
    #      steps when it is shorter than the base), each mapped linearly with +-MARGIN s overlap, cross-faded (cosine) at the joins
    BG, BL = local_rots(BQ); SG, SL = local_rots(SQ); ts = np.arange(len(SP)) / sf; Tb = tb[-1]; Ts = ts[-1]
    jg = {k: float(v) for k, v in (x.split('=') for x in a.jgain.split(',') if x)}; joints = a.joints.split(',')
    sel = (ts >= w0) & (ts <= w1)
    ms = {n: qmean(SL[sel, J[n]]) for n in joints}
    sdev = {n: Rot.from_matrix(np.swapaxes(ms[n], -1, -2)[None] @ SL[:, J[n]]).as_rotvec() for n in joints}   # source deviation, all frames
    MARGIN = 0.12
    if a.sync == 'steps':
        bh = heel_strikes(BP, bf); sh = [e for e in heel_strikes(SP, sf) if w0 <= e[0] / sf <= w1]
        xb = [e[0] / bf for e in bh]; fb = [e[1] for e in bh]; xs = [e[0] / sf for e in sh]; fs = [e[1] for e in sh]
        if len(xs) < 3 or len(xb) < 2: raise SystemExit(f'too few strikes: base {bh} src {sh}')
        db = np.mean(np.diff(xb))
        while xb[0] > 0: xb.insert(0, xb[0] - db); fb.insert(0, 'L' if fb[0] == 'R' else 'R')            # virtual strikes to cover [0, Tb]
        while xb[-1] < Tb: xb.append(xb[-1] + db); fb.append('L' if fb[-1] == 'R' else 'R')
        SI = [(xs[i], xs[i + 1], fs[i]) for i in range(len(xs) - 1)]
        best = None
        for c0 in range(len(SI)):
            if SI[c0][2] != fb[0]: continue
            seq = []; c = c0
            for k in range(len(xb) - 1):
                if c >= len(SI): c = 0 if SI[0][2] == fb[k] else 1
                seq.append(c); c += 1
            rate = np.array([(SI[c][1] - SI[c][0]) / (xb[k + 1] - xb[k]) for k, c in enumerate(seq)])
            wraps = sum(1 for k in range(1, len(seq)) if seq[k] != seq[k - 1] + 1)
            score = np.std(np.log(rate)) + 0.15 * wraps
            if best is None or score < best[0]: best = (score, seq, rate, wraps)
        _, seq, rate, wraps = best
        acc = {n: np.zeros((len(tb), 3)) for n in joints}; wsum = np.zeros(len(tb)); tau = np.full(len(tb), np.nan)
        for k, c in enumerate(seq):
            b0, b1 = xb[k], xb[k + 1]; s0, s1 = SI[c][0], SI[c][1]; r = (s1 - s0) / (b1 - b0)
            m = (tb >= b0 - MARGIN) & (tb <= b1 + MARGIN)
            tq = np.clip(s0 + (tb[m] - b0) * r, 0, Ts)
            wgt = np.ones(m.sum()); lo = tb[m] < b0 + MARGIN; hi = tb[m] > b1 - MARGIN
            wgt[lo] = np.minimum(wgt[lo], 0.5 - 0.5 * np.cos(np.pi * (tb[m][lo] - (b0 - MARGIN)) / (2 * MARGIN)))
            wgt[hi] = np.minimum(wgt[hi], 0.5 - 0.5 * np.cos(np.pi * ((b1 + MARGIN) - tb[m][hi]) / (2 * MARGIN)))
            wgt = np.maximum(wgt, 1e-4)
            for n in joints:
                acc[n][m] += wgt[:, None] * np.stack([np.interp(tq, ts, sdev[n][:, i]) for i in range(3)], 1)
            wsum[m] += wgt; tau[m] = np.where(np.isnan(tau[m]), tq, tau[m])
        devs = {n: acc[n] / wsum[:, None] for n in joints}
        info = {'sync': 'steps', 'base_steps': len(seq), 'src_steps': len(SI), 'seq': seq, 'wraps': wraps, 'rate_min': float(rate.min()),
                'rate_max': float(rate.max()), 'base_hs': np.round(xb, 3).tolist(), 'src_hs': np.round(xs, 3).tolist()}
    else:
        tau = w0 + (w1 - w0) * tb / Tb; info = {'sync': 'uniform', 'rate': (w1 - w0) / Tb}
        devs = {n: np.stack([np.interp(tau, ts, sdev[n][:, i]) for i in range(3)], 1) for n in joints}
    OL = BL.copy(); stats = {}
    for n in joints:
        j = J[n]; dev = devs[n]; mb = qmean(BL[:, j])
        if a.smooth > 0: dev = gaussian_filter1d(dev, a.smooth * bf, axis=0, mode='nearest')
        if a.hp > 0: dev = dev - gaussian_filter1d(dev, a.hp * bf, axis=0, mode='nearest')
        dev = dev * a.gain * jg.get(n, 1.0)
        if a.pitch_hp > 0: dev[:, 0] = dev[:, 0] - gaussian_filter1d(dev[:, 0], a.pitch_hp * bf, axis=0, mode='nearest')
        if a.pitch_clamp is not None:
            c = np.radians(a.pitch_clamp); x = dev[:, 0]; dev[:, 0] = np.where(x > 0, c * np.tanh(x / c), x)
        mean = mb if a.mode == 'osc' else (Rot.from_matrix(mb) * Rot.from_rotvec(a.post * Rot.from_matrix(mb.T @ ms[n]).as_rotvec())).as_matrix()
        OL[:, j] = mean[None] @ Rot.from_rotvec(dev).as_matrix()
        stats[n] = {'dev_p95_deg': float(np.degrees(np.percentile(np.linalg.norm(dev, axis=1), 95))),
                    'base_dev_p95_deg': float(np.degrees(np.percentile(Rot.from_matrix(np.swapaxes(mb, -1, -2)[None] @ BL[:, j]).magnitude(), 95)))}
    # ---- level: base pelvis slow pitch drift (world, about the body left axis, + = forward) cancelled at Spine1
    if a.level > 0:
        lat = BP[:, J['L_Hip']] - BP[:, J['R_Hip']]; lat[:, 1] = 0; lat /= np.linalg.norm(lat, axis=1)[:, None]; fw = np.cross(lat, [0, 1, 0])
        up = BG[:, 0][:, :, 1]; pp = np.arctan2(np.sum(up * fw, 1), up[:, 1]); drift = gaussian_filter1d(pp, a.level * bf, mode='nearest'); drift -= drift.mean()
        info['level_drift_deg_p5_p95'] = np.degrees(np.percentile(drift, [5, 95])).round(2).tolist()
        OL[:, J['Spine1']] = Rot.from_rotvec(np.stack([-drift, 0 * drift, 0 * drift], 1)).as_matrix() @ OL[:, J['Spine1']]
    # ---- extra posture about the body left axis (pelvis frame x = left in T-pose convention)
    for n, d in (('Spine2', a.lean / 2), ('Spine3', a.lean / 2), ('Neck', a.head_down / 2), ('Head', a.head_down / 2)):
        if d: OL[:, J[n]] = OL[:, J[n]] @ Rot.from_rotvec([np.radians(d), 0, 0]).as_matrix()
    # ---- FK globals (positions of the changed chain recomputed for QA/consistency; legs/pelvis untouched)
    OG = BG.copy(); OP = BP.copy(); rest = np.array(bd['rest'], float)
    for j in range(22):
        if PAR[j] < 0: continue
        OG[:, j] = OG[:, PAR[j]] @ OL[:, j]
        if j in (3, 6, 9, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21):
            OP[:, j] = OP[:, PAR[j]] + np.einsum('fij,j->fi', OG[:, PAR[j]], rest[j] - rest[PAR[j]])
    out = dict(bd); out['P'] = OP.round(5).tolist(); out['Q'] = Rot.from_matrix(OG.reshape(-1, 3, 3)).as_quat().reshape(len(BP), 22, 4).round(6).tolist()
    out['source'] = dict(bd.get('source', {})); out['source']['carriage'] = {
        'tag': a.tag, 'src': a.src, 'src_licence': sd.get('source', {}).get('licence') if isinstance(sd.get('source'), dict) else None,
        'mode': a.mode, 'gain': a.gain, 'jgain': jg, 'joints': a.joints, 'hp': a.hp, 'post': a.post, 'lean': a.lean, 'head_down': a.head_down,
        'win': [w0, w1], 'mirror': a.src_mirror, 'pitch_hp': a.pitch_hp, 'pitch_clamp': a.pitch_clamp, 'level': a.level, **info, 'stats': stats}
    json.dump(out, open(a.out, 'w'))
    print(f'{a.out}: {info}'); print('  dev p95 deg (src -> layer | base):', {k: (round(v['dev_p95_deg'], 1), round(v['base_dev_p95_deg'], 1)) for k, v in stats.items()})


if __name__ == '__main__':
    main()
