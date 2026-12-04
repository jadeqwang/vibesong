# free_mocap (round 2, Charlie fork): splice a free-mocap action into the scene's blocking -> a world take in SONG time for retarget --place world.
# The capture's POSE (time-warped through knots, yaw-aligned to the blocking, scaled to the hero) rides on the blocking's (engine dump's)
# pelvis xz; the pelvis height = the dump's ground under the feet + the capture's own pelvis height over ITS floor (stance), or the dump's
# ballistic pelvis path + an offset eased between the take-off / landing values (flight windows: the engine's trampoline / glide boost,
# which no real jump can do). Contacts = the capture's (off in flight); ground_track = the dump's.
#   .venv/bin/python -I bakeoff/free_mocap/tools/splice.py SPEC.json
# SPEC: {"cap": capture take, "dump": dump take (blocking + ground), "out", "leg_m": hero leg length (m), "fps": 60,
#        "knots": [[song_t, cap_t], ...] (monotone), "flight": [[t0, t1], ...], "yaw_at": [t0, t1] (dump heading window; default whole),
#        "cap_yaw_at": [c0, c1] (capture heading window, capture time), "flight_zero_start": true (a flight window starting at the
#        splice start begins exactly on the dump pelvis: the splice takes over in the air)}
import json, sys, numpy as np

S = json.load(open(sys.argv[1])); C = json.load(open(S['cap'])); D = json.load(open(S['dump']))
n = C['names']; ix = {k: i for i, k in enumerate(n)}
CP = np.array(C['P']); CQ = np.array(C['Q']); ct = C.get('t0', 0.0) + np.arange(len(CP)) / C['fps']
DP = np.array(D['P']); dt = D['t0'] + np.arange(len(DP)) / D['fps']
K = np.array(S['knots'], float); fps = S.get('fps', 60); a, b = K[0, 0], K[-1, 0]
st = np.arange(a, b + 1e-9, 1.0 / fps); cs = np.interp(st, K[:, 0], K[:, 1])
rest = np.array(C['rest']); leg = np.linalg.norm(rest[ix['L_Hip']] - rest[ix['L_Knee']]) + np.linalg.norm(rest[ix['L_Knee']] - rest[ix['L_Ankle']])
s = S['leg_m'] / leg


def interp_frames(X, t, tq):   # linear per component
    sh = X.shape; Y = X.reshape(len(X), -1); return np.stack([np.interp(tq, t, Y[:, k]) for k in range(Y.shape[1])], 1).reshape((len(tq),) + sh[1:])


def slerp_frames(Q, t, tq):
    out = np.empty((len(tq),) + Q.shape[1:])
    for k, x in enumerate(tq):
        i = int(np.clip(np.searchsorted(t, x) - 1, 0, len(t) - 2)); w = float(np.clip((x - t[i]) / (t[i + 1] - t[i]), 0, 1))
        qa, qb = Q[i], Q[i + 1].copy(); dot = np.sum(qa * qb, -1); qb[dot < 0] *= -1
        q = qa * (1 - w) + qb * w; out[k] = q / np.linalg.norm(q, axis=-1, keepdims=True)
    return out


P = interp_frames(CP, ct, cs); Q = slerp_frames(CQ, ct, cs)
flags = {sd: np.interp(cs, ct, np.array(C['contact'][sd]['flag'], float)) > 0.5 for sd in ('L', 'R')}


def heading(PP):   # facing yaw (rad, atan2(x, z)) from the hips' left axis: forward = left x up
    l = PP[:, ix['L_Hip']] - PP[:, ix['R_Hip']]; l = l.mean(0); f = np.array([l[2], 0.0, -l[0]]); return np.arctan2(f[0], f[2])


ya = S.get('yaw_at', [a, b]); m = (dt >= ya[0]) & (dt <= ya[1]); hd = heading(DP[m])
ca = S.get('cap_yaw_at'); hc = heading(CP[(ct >= ca[0]) & (ct <= ca[1])]) if ca else heading(P)
yaw = hd - hc; c_, s_ = np.cos(yaw), np.sin(yaw); R = np.array([[c_, 0, s_], [0, 1, 0], [-s_, 0, c_]]); qy = np.array([0, np.sin(yaw / 2), 0, np.cos(yaw / 2)])


def qmul(a_, b_):
    x1, y1, z1, w1 = a_[..., 0], a_[..., 1], a_[..., 2], a_[..., 3]; x2, y2, z2, w2 = b_[..., 0], b_[..., 1], b_[..., 2], b_[..., 3]
    return np.stack([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2, w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2], -1)


cfloor = float(np.percentile(np.minimum(CP[:, ix['L_Ankle'], 1], CP[:, ix['R_Ankle'], 1]), 2))   # capture ankle height when planted
rel = (P - P[:, :1]) * s; rel = np.einsum('ij,fkj->fki', R, rel)                                   # pose about the pelvis, hero scale, turned
hip_h = (P[:, 0, 1] - cfloor) * s                                                                   # capture pelvis over its planted-ankle level
Dh = interp_frames(DP[:, 0], dt, st); gL = np.interp(st, dt, D['ground_track']['L']); gR = np.interp(st, dt, D['ground_track']['R'])
dank = float(np.percentile(np.minimum(DP[:, ix['L_Ankle'], 1] - np.array(D['ground_track']['L']), DP[:, ix['R_Ankle'], 1] - np.array(D['ground_track']['R'])), 2))   # dump planted ankle over ground
# capture-root xz motion (turned, scaled) relative to its start, added to the dump's xz? -> no: the blocking owns the path (dump xz)
y = np.minimum(gL, gR) + dank + hip_h
fl = np.zeros(len(st), bool)
for f0, f1 in S.get('flight', []):
    w = (st >= f0) & (st <= f1); fl |= w
    i0 = int(np.argmin(abs(st - f0))); i1 = int(np.argmin(abs(st - f1)))
    o0 = 0.0 if (S.get('flight_zero_start') and i0 == 0) else y[i0] - Dh[i0, 1]; o1 = y[i1] - Dh[i1, 1]; u = np.clip((st[w] - f0) / max(f1 - f0, 1e-6), 0, 1)
    y[w] = Dh[w, 1] + o0 * (1 - u) + o1 * u
    flags['L'][w] = False; flags['R'][w] = False
root = np.stack([Dh[:, 0], y, Dh[:, 2]], 1)
PO = root[:, None, :] + rel; QO = qmul(np.broadcast_to(qy, Q.shape), Q)
QO /= np.linalg.norm(QO, axis=-1, keepdims=True)
T = {'format': 'playthru-take-v1', 'fps': fps, 't0': float(a), 'names': n, 'parents': C['parents'], 'rest': (rest * s).round(5).tolist(),
     'P': PO.round(5).tolist(), 'Q': QO.round(6).tolist(), 'contact': {sd: {'flag': flags[sd].astype(int).tolist()} for sd in ('L', 'R')},
     'ground_track': {'L': gL.round(5).tolist(), 'R': gR.round(5).tolist()},
     'source': {'kind': 'free_mocap splice', 'cap': S['cap'], 'dump': S['dump'], 'knots': S['knots'], 'scale': s, 'yaw_deg': float(np.degrees(yaw)),
                'licence': C.get('source', {}).get('licence', 'CMU-mocap-terms')}}
json.dump(T, open(S['out'], 'w'))
print('SPLICE', S['out'], f'{a:.3f}-{b:.3f}', 'frames', len(st), 'scale', round(s, 3), 'yaw', round(float(np.degrees(yaw)), 1), 'flight frames', int(fl.sum()),
      'cap floor', round(cfloor, 3), 'dump ankle', round(dank, 3))
