# free_mocap (round 2): place a free-mocap ACTION clip (a playthru take, e.g. a converted CMU trial) into the act-3 world as a
# motion-sources segment: piecewise time map (source s -> song s; repeat a source time for a hold), scale to the hero (retarget's leg
# ratio), rigid yaw + move from 2+ anchors (a joint of the clip at a source time -> world xz), per-foot ground from a reference take
# (playthru take_fit --ground-ref), optional crossfade splices, retarget --place world.
#   .venv/bin/python bakeoff/free_mocap/tools/clip_fit.py SPEC.json
# SPEC: {"id", "hero", "take": clip take, "map": [[src, song], ...] (monotone in song), "scale": s | "auto",
#        "anchors": [{"src": t, "joint": "R_Wrist"|"hipmid"|..., "xz": [x, z], "w": 1}], "yaw_deg": optional fixed yaw (then anchors only move),
#        "ground_ref": take with ground_track (world), "fps": 120, "mirror": false, "looks": [[a, b, [x, y, z]]] (take_gaze, optional)}
import json, os, subprocess, sys, numpy as np
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); VS = os.path.normpath(f'{H}/../..'); PY = f'{VS}/.venv/bin/python'
PT = os.path.expanduser('~/Documents/playthru/motion')


def run(c):
    r = subprocess.run([str(x) for x in c], capture_output=True, text=True)
    if r.returncode: raise SystemExit(' '.join(map(str, c[:3])) + '\n' + r.stdout[-1500:] + r.stderr[-2500:])
    return r.stdout.strip()


def qmul(a, b):
    x1, y1, z1, w1 = np.moveaxis(a, -1, 0); x2, y2, z2, w2 = np.moveaxis(b, -1, 0)
    return np.stack([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2, w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2,
                     w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2], -1)


def nlerp(a, b, w):
    b = np.where((np.sum(a * b, -1) < 0)[..., None], -b, b); q = a * (1 - w) + b * w; return q / np.linalg.norm(q, axis=-1, keepdims=True)


S = json.load(open(sys.argv[1])); sid = S['id']; h = S['hero']; out = f'{H}/takes/{sid}'
T = json.load(open(S['take'] if os.path.isabs(S['take']) else f'{H}/{S["take"]}')); n = T['names']; ix = {k: i for i, k in enumerate(n)}
P = np.array(T['P']); Q = np.array(T['Q']); fs = T['fps']; ts = T.get('t0', 0.0) + np.arange(len(P)) / fs
CL = {sd: np.array(T['contact'][sd]['flag'], float) for sd in 'LR'}
if S.get('mirror'):   # subject's left <-> right (x -> -x): swap L_/R_ joints, mirror positions and rotations
    perm = [ix[k.replace('L_', 'X_').replace('R_', 'L_').replace('X_', 'R_')] for k in n]
    P = P[:, perm] * [-1, 1, 1]; Q = Q[:, perm] * [1, -1, -1, 1]; CL = {'L': CL['R'], 'R': CL['L']}
# 1. time map -> song-time frames
M = np.array(S['map'], float); fps = S.get('fps', 120); song = np.arange(M[0, 1], M[-1, 1] + 1e-9, 1 / fps)
src = np.interp(song, M[:, 1], M[:, 0])
k = np.clip(np.searchsorted(ts, src) - 1, 0, len(ts) - 2); w = np.clip((src - ts[k]) / (ts[k + 1] - ts[k]), 0, 1)[:, None]
P2 = P[k] * (1 - w[..., None]) + P[k + 1] * w[..., None]; Q2 = nlerp(Q[k], Q[k + 1], w[..., None])
C2 = {sd: (CL[sd][np.where(w[:, 0] < 0.5, k, k + 1)] > 0.5).astype(int) for sd in 'LR'}
# 2. scale + rigid yaw / move from anchors
s = S['scale']
if s == 'auto':
    tmp = f'{H}/out/_scale_{sid}.glb'
    r = run([PY, f'{PT}/retarget.py', '--char', f'{VS}/bakeoff/common/characters/{S.get("char", h)}.glb', '--take', S['take'] if os.path.isabs(S['take']) else f'{H}/{S["take"]}', '--out', tmp, '--align', 'none'])
    s = json.loads(r.splitlines()[-1].split('RETARGET ')[1].split('} {')[0] + '}')['scale']
P2 = P2 * s


def jpos(Pm, tsrc, jn):
    i = int(np.argmin(abs(ts - tsrc)))
    j = (P[i, ix['L_Hip']] + P[i, ix['R_Hip']]) / 2 if jn == 'hipmid' else (P[i, ix['L_Wrist']] + P[i, ix['R_Wrist']]) / 2 if jn == 'wristmid' else P[i, ix[jn]]
    return j * s


A = S['anchors']; src_pts = np.array([jpos(P2, a['src'], a['joint'])[[0, 2]] for a in A]); dst = np.array([a['xz'] for a in A], float)
wt = np.array([a.get('w', 1.0) for a in A])[:, None]
cs = (src_pts * wt).sum(0) / wt.sum(); cd = (dst * wt).sum(0) / wt.sum()
if 'yaw_deg' in S: yaw = np.radians(S['yaw_deg'])
else:
    X = (src_pts - cs) * wt; Y = dst - cd; hcross = np.sum(X[:, 0] * Y[:, 1] - X[:, 1] * Y[:, 0]); hdot = np.sum(X[:, 0] * Y[:, 0] + X[:, 1] * Y[:, 1])
    yaw = -np.arctan2(hcross, hdot)   # rotation about +Y (x' = x cos + z sin, z' = -x sin + z cos)
c_, s_ = np.cos(yaw), np.sin(yaw); Ry = np.array([[c_, 0, s_], [0, 1, 0], [-s_, 0, c_]])
rc = Ry @ np.array([cs[0], 0, cs[1]]); tr = np.array([cd[0] - rc[0], 0, cd[1] - rc[2]])
P2 = np.einsum('ij,fkj->fki', Ry, P2) + tr; qy = np.array([0, np.sin(yaw / 2), 0, np.cos(yaw / 2)]); Q2 = qmul(np.broadcast_to(qy, Q2.shape), Q2)
res = [float(np.linalg.norm((Ry @ np.array([p[0], 0, p[1]]) + tr)[[0, 2]] - d)) for p, d in zip(src_pts, dst)]
# ground: the clip's sole level -> 0 (its own floor), then take_fit adds the reference ground under each foot
g0 = np.percentile(np.minimum(P2[:, ix['L_Foot'], 1], P2[:, ix['R_Foot'], 1]), 3) - T.get('ground_m', 0.0) * s * 0
P2[:, :, 1] -= float(T.get('ground_m', 0.0)) * s
if S.get('own_floor'):   # [[song t, source floor level (m)], ...]: the clip's own support height (e.g. a platform it jumps onto), removed
    # before the scene's ground is added under each foot (ramped between the knots)
    F_ = np.array(S['own_floor'], float); P2[:, :, 1] -= s * np.interp(song, F_[:, 0], F_[:, 1])[:, None]
Tn = {'format': 'playthru-take-v1', 'fps': fps, 't0': float(song[0]), 'names': n, 'parents': T['parents'], 'rest': T['rest'], 'P': P2.round(5).tolist(),
      'Q': Q2.round(6).tolist(), 'contact': {sd: {'flag': C2[sd].tolist()} for sd in 'LR'}, 'ground_m': 0.0,
      'source': {'kind': 'free_mocap clip_fit', 'clip': S['take'], 'map': S['map'], 'scale': s, 'yaw_deg': float(np.degrees(yaw)), 'licence': T.get('source', {}).get('licence', 'see clip')}}
json.dump(Tn, open(f'{out}.placed.json', 'w'))
if S.get('ground_steps'):   # (jumps onto a higher level) MANUAL mode instead of take_fit: residuals of the first / last anchor ramped
    # (smoothstep) over S['air'] = [ta, tb], an extra lift ramp S['lift'] = [[t, dy], ...], per-foot ground = a step function of song time
    # S['ground_steps'] = [[t, level], ...] (level from t on), contacts = sole within 4 cm of that ground and slower than 0.4 m/s
    e0 = dst[0] - (Ry @ np.array([src_pts[0][0], 0, src_pts[0][1]]) + tr)[[0, 2]]; e1 = dst[-1] - (Ry @ np.array([src_pts[-1][0], 0, src_pts[-1][1]]) + tr)[[0, 2]]
    ta, tb = S['air']; x = np.clip((song - ta) / (tb - ta), 0, 1); x = x * x * (3 - 2 * x)
    off = e0[None] * (1 - x[:, None]) + e1[None] * x[:, None]; P2[:, :, 0] += off[:, 0, None]; P2[:, :, 2] += off[:, 1, None]
    if S.get('lift'): L_ = np.array(S['lift'], float); P2[:, :, 1] += np.interp(song, L_[:, 0], L_[:, 1])[:, None]
    gs = np.array(S['ground_steps'], float); gl = gs[np.clip(np.searchsorted(gs[:, 0], song, side='right') - 1, 0, len(gs) - 1), 1]
    P2[:, :, 1] += gl[0] if False else 0.0
    P2[:, :, 1] += gs[0, 1]   # the clip's own floor (0) -> the first level; its own rise carries it up (with the lift ramp)
    con = {}
    for sd in 'LR':
        fy = np.minimum(P2[:, ix[sd + '_Foot'], 1], P2[:, ix[sd + '_Ankle'], 1] - 0.06); v = np.r_[0, np.linalg.norm(np.diff(P2[:, ix[sd + '_Foot']], axis=0), axis=1) * fps]
        con[sd] = {'flag': ((fy - gl < 0.05) & (v < 0.5)).astype(int).tolist()}
    Tn.update({'P': P2.round(5).tolist(), 'contact': con, 'ground_track': {sd: gl.round(4).tolist() for sd in 'LR'}})
    json.dump(Tn, open(f'{out}.final.json', 'w'))
# 3. per-foot ground from the reference (identity fit: one mark = the clip's own hipmid at its first frame, yaw 0 fixed)
hm = (P2[:, ix['L_Hip']] + P2[:, ix['R_Hip']]) / 2
if S.get('ground_steps'): marks = None
marks = [[song[0], hm[0, 0], hm[0, 2], 1.0]]
if S.get('spread'):   # exact anchors, the leftover spread over the clip's TRAVEL (take_fit): each anchor -> a hipmid mark at its song time,
    # moved by that anchor's residual (so the anchored joint lands exactly)
    marks = []
    for a, p_, d in zip(A, src_pts, dst):
        e = d - (Ry @ np.array([p_[0], 0, p_[1]]) + tr)[[0, 2]]; tsg = float(np.interp(a['src'], M[:, 0], M[:, 1])) if 'song' not in a else a['song']
        i = int(np.argmin(abs(song - tsg))); marks.append([tsg, hm[i, 0] + e[0], hm[i, 2] + e[1], 1.0])
if not S.get('ground_steps'):
  c = [PY, f'{PT}/take_fit.py', '--take', f'{out}.placed.json', '--out', f'{out}.final.json', '--scale', 1.0, '--hipmid', '--ground-ref', S['ground_ref'],
     '--fix-yaw', '--yaw', 0.0, '--report', f'{out}.fit.report.json'] + (['--warp'] if S.get('spread') == 'warp' else [])
  for m in marks: c += ['--mark', *m]
  print(run(c).splitlines()[-1][:300])
if S.get('looks'):
    lk = sum([['--look', a, b, *tg] for a, b, tg in S['looks']], [])
    print(run([PY, f'{PT}/take_gaze.py', '--take', f'{out}.final.json', '--out', f'{out}.final.json', '--pitch-offset', S.get('pitch_offset', 0)] + lk)[-200:])
os.makedirs(f'{H}/anim', exist_ok=True)
r = run([PY, f'{PT}/retarget.py', '--char', f'{VS}/bakeoff/common/characters/{S.get("char", h)}.glb', '--take', f'{out}.final.json', '--out', f'{H}/anim/{sid}.glb',
         '--clip', sid, '--align', 'none', '--place', 'world', '--world_ground', '0.0', '--ground', '0.0'])
print('CLIP_FIT', sid, 'scale', round(s, 4), 'yaw', round(float(np.degrees(yaw)), 1), 'anchor residual cm', [round(x * 100, 1) for x in res], 'song', round(song[0], 3), round(song[-1], 3))
print(r.splitlines()[-1][:300])
