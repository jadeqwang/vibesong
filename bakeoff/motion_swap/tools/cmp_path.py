# compare a swap take's hip-mid path with the dump's: cmp_path.py <spec id> <dump seg> <a> <b> [step]
import json, sys, numpy as np
sid, seg, a, b = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]); st = float(sys.argv[5]) if len(sys.argv) > 5 else 0.1
def hm(T):
    P = np.array(T['P']); ix = {n: i for i, n in enumerate(T['names'])}; t = T['t0'] + np.arange(len(P)) / T['fps']
    hl = P[:, ix['L_Hip']] - P[:, ix['R_Hip']]
    return t, 0.5 * (P[:, ix['L_Hip']] + P[:, ix['R_Hip']]), np.degrees(np.arctan2(-hl[:, 2], hl[:, 0])), T['contact']
S = json.load(open(f'takes/{sid}.final.json')); hero = sid.rsplit('_', 1)[1]; D = json.load(open(f'../act3_cast/takes/{seg}_{hero}.json'))
ts, ps, fs, cs = hm(S); td, pd, fd, _ = hm(D)
for x in np.arange(a, b + 1e-9, st):
    i = int(np.argmin(abs(ts - x))); j = int(np.argmin(abs(td - x)))
    v = np.linalg.norm(ps[min(i + 3, len(ps) - 1), [0, 2]] - ps[max(i - 3, 0), [0, 2]]) / (ts[min(i + 3, len(ps) - 1)] - ts[max(i - 3, 0)])
    print(f"{x:7.2f} swap {ps[i,0]:6.2f} {ps[i,2]:6.2f} f{fs[i]:5.0f} v{v:4.2f} c{cs['L']['flag'][i]}{cs['R']['flag'][i]} | dump {pd[j,0]:6.2f} {pd[j,2]:6.2f} f{fd[j]:5.0f}  d {np.linalg.norm(ps[i,[0,2]]-pd[j,[0,2]]):.2f}")
