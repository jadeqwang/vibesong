# cast_fix mc2: hands-in-pockets QA from a bench pose dump (out/<cand>.pose.json, reach layers dump series reach_<Hand>):
#   - palm centre vs pocket target distance while the hand is fully in (weight > 0.99): median / p95 / max cm; wrist angle max
#   - finger hiding: skinned hand surface samples past the palm centre (finger side) vs the jeans surface (dump jeans samples,
#     local PCA plane oriented away from the thigh axis): % outside (> 4 mm proud of the denim), worst protrusion cm
#   (motion swap copy: act3 cast dump, frames inside charlie_extra.json's pocket windows only)
#   .venv/bin/python pocket_qa.py <x.pose.json>   -> prints + <x>.pockets.json
import sys, os, json, numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
c = sys.argv[1]; D = json.load(open(c)); WIN = json.load(open('/home/jade/Documents/vibesong/bakeoff/act3_cast/cast/charlie_extra.json')); ch = D['characters']['charlie']
T = np.array(ch['t']); jn = ch['joints']; JP = np.array(ch['pos']).reshape(len(T), len(jn), 3)
HN = ch['extra']['hand']['names']; HP = np.array(ch['extra']['hand']['pos']).reshape(len(T), len(HN), 3)
S = ch['surface']; ST = np.array(S['t']); lab = np.array(S['labels']); col = np.array(S['colors'], float); SP = [np.array(p) for p in S['pos']]
jeans = np.isin(lab, ['Hips', 'LeftUpLeg', 'RightUpLeg']) & (col[:, 2] > col[:, 0] + 8)       # denim (blue) samples
out = {}
for hand in ('Left', 'Right'):
    k = 'reach_' + hand
    if k not in ch['extra']: continue
    Ser = np.array(ch['extra'][k]['pos'], float).reshape(len(T), 3, 3); tgt, got, wv = Ser[:, 0], Ser[:, 1], Ser[:, 2]
    PW = next(L for L in WIN['layers'] if L['hand'] == hand)['windows']
    inw = np.zeros(len(T), bool)
    for w in PW: inw |= (T >= w['window'][0] + w['blend_in_s'] + 0.05) & (T <= w['window'][1] - 0.02)
    full = (wv[:, 0] > 0.99) & inw; dist = np.linalg.norm(tgt - got, axis=1)[full] * 100
    r = {'frames_in_pocket': int(full.sum()), 'palm_target_cm': {'median': round(float(np.median(dist)), 2), 'p95': round(float(np.percentile(dist, 95)), 2),
         'max': round(float(dist.max()), 2)} if full.any() else None, 'wrist_deg_max': round(float(wv[full, 1].max()), 1) if full.any() else None}
    hs = lab == hand + 'Hand'; ups = jn.index(hand + 'UpLeg'); lgs = jn.index(hand + 'Leg')
    iw, im = HN.index(hand + 'Hand'), HN.index(hand + 'HandMiddle1')
    fo, fn, prot = 0, 0, []
    for si, ts in enumerate(ST):
        f = int(np.argmin(np.abs(T - ts)))
        if not full[f]: continue
        P = SP[si]; Jx = P[jeans]; H = P[hs]
        palm = got[f]; dh = HP[f, im] - HP[f, iw]; dh /= np.linalg.norm(dh)
        H = H[(H - palm) @ dh > 0.0]                                          # finger side of the palm centre
        a0, a1 = JP[f, ups], JP[f, lgs]; ax = (a1 - a0) / np.linalg.norm(a1 - a0)
        for h in H:
            dd = np.linalg.norm(Jx - h, axis=1); nn = np.argsort(dd)[:10]
            if dd[nn[-1]] > 0.05: continue
            Q = Jx[nn]; cen = Q.mean(0); n = np.linalg.svd(Q - cen, full_matrices=False)[2][2]
            rad = cen - (a0 + ax * ((cen - a0) @ ax))
            if n @ rad < 0: n = -n
            s = (h - cen) @ n; fn += 1
            if s > 0.004: fo += 1; prot.append(s)
    r['finger_samples'] = fn; r['finger_outside_pct'] = round(100 * fo / max(fn, 1), 1); r['finger_protrusion_cm_max'] = round(100 * max(prot), 2) if prot else 0.0
    out[hand] = r
print(c, json.dumps(out))
json.dump(out, open(c.replace('.pose.json', '.pockets.json'), 'w'), indent=1)
