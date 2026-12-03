# Raw 100STYLE BVH window -> playthru-take-v1 (no time warp, no path bend, no pitch correction), so playthru retarget.py and
# ARP Remap see exactly the same source frames. Reuses playthru motion/make_take.py's BVH loader + 100style profile + contact rule.
#   python bvh2take_raw.py BVH F0 F1 OUT.json
import sys, json, os
import numpy as np
sys.path.insert(0, os.path.expanduser('~/Documents/playthru/motion'))
import make_take as mt

bvh, f0, f1, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
names, Gr, Gp, rest, fps = mt.load_bvh(bvh, f0, f1, 0.01)
ix = {n: i for i, n in enumerate(names)}; B2S = mt.PROFILES['100style']['map']
sj = [ix[B2S[s]] for s in mt.SMPL]
P = np.stack([Gp[j] for j in sj], 1); G = np.stack([Gr[j] for j in sj], 1); RS = np.stack([rest[j] for j in sj], 0); RS = RS - RS[0]
F = len(P); S = mt.SMPL
H = P[:, 0]; Hs = mt.smooth(H, fps); v = np.gradient(Hs, axis=0) * fps; v[:, 1] = 0; fw = v / np.maximum(np.linalg.norm(v, axis=1), 1e-6)[:, None]
cont = {}
for s, (ank, toe) in {'L': ('L_Ankle', 'L_Foot'), 'R': ('R_Ankle', 'R_Foot')}.items():   # same rule as make_take (Zeni + heel down)
    xa = mt.smooth(np.sum((P[:, S.index(ank)] - H) * fw, 1), 5); xt = mt.smooth(np.sum((P[:, S.index(toe)] - H) * fw, 1), 5); w = int(0.15 * fps)
    hs = [i for i in range(w, F - w) if xa[i] == xa[i - w:i + w + 1].max()]; to = [i for i in range(w, F - w) if xt[i] == xt[i - w:i + w + 1].min()]
    c = np.zeros(F, bool)
    for h0 in hs:
        nx = [b for b in to if b > h0]
        if nx: c[h0:nx[0]] = True
    if to and (not hs or to[0] < hs[0]): c[:to[0]] = True
    if hs and (not to or to[-1] < hs[-1]): c[hs[-1]:] = True
    ay = P[:, S.index(ank), 1]; c &= (ay - np.percentile(ay, 5)) < 0.015
    cont[s] = c
take = {'format': 'playthru-take-v1', 'fps': fps, 'names': S, 'parents': mt.PAR, 'rest': RS.round(5).tolist(), 'L': F,
        'P': P.round(5).tolist(), 'Q': mt.m2q(G).round(6).tolist(),
        'contact': {s: {'flag': cont[s].astype(int).tolist()} for s in 'RL'},
        'source': {'bvh': os.path.basename(bvh), 'f0': f0, 'f1': f1, 'kind': 'raw window (arp_spike)'}}
json.dump(take, open(out, 'w'))
d = H[-1] - H[0]
print(out, F, 'frames', 'travel', np.round(d, 2), 'contacts L/R', int(cont['L'].sum()), int(cont['R'].sum()))
