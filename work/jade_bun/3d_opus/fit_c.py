"""Bun c pencil fit. Directions fixed to bun b's (front +-44 deg, profile_l 16.5/-24.6 = the 41 deg X); solve each cap position so the
shaft passes through the new knot: caps near the painted caps (front, back, profile_l, high_front), back-view tips at the painted tips
below the knot, and the real constraints: axis-to-skull clearance >= CLR, ferrule+wood above the hair (first hit), >= 70 mm inside hair,
tip exits the hair 8..45 mm, crossing inside hair, pencil-pencil axis gap >= 2r+2 mm.
usage: fit_c.py HAIR.npz PENS_b.json OUT.json [width]"""
import sys, json, numpy as np, trimesh
from scipy.spatial import cKDTree
from lib3d import cams, CORE, GLB, load_mesh, ROOT
from pencil_fit import OWN
hp, pb, out = sys.argv[1:4]; width = float(sys.argv[4]) if len(sys.argv) > 4 else 1.4
P = json.load(open(ROOT + '/work/jade_bun/v5/pencils.json')); B = json.load(open(pb))
h = np.load(hp); hair = trimesh.Trimesh(h['V'], h['F'], process=False)
kf = h['F'][h['region'][h['F'][:, 0]] == 4]; knotm = trimesh.Trimesh(h['V'], kf, process=False); KC = h['V'][np.unique(kf)].mean(0)
KMIN = float(__import__('os').environ.get('KMIN', .035))
bv, bf = load_mesh(GLB(CORE), 'Body'); bf = bf[bv[bf][:, :, 1].min(1) > 1.25]; head = trimesh.Trimesh(bv, bf, process=False)
tri = bv[bf]; longest = np.linalg.norm(tri - np.roll(tri, 1, axis=1), axis=2).max(1); sub = np.maximum(1, np.ceil(longest / .002).astype(int)); pcs = []; nrm = []
for n in np.unique(sub):
    q = tri[sub == n]; nn = head.face_normals[sub == n]
    for i in range(n + 1):
        for j in range(n + 1 - i): pcs.append(q[:, 0] + (q[:, 1] - q[:, 0]) * i / n + (q[:, 2] - q[:, 0]) * j / n); nrm.append(nn)
S = np.concatenate(pcs); SN = np.concatenate(nrm); skull = cKDTree(S)
R = .004 * 1.25 * width; CLR = R + .006; GAP = 2 * R + .002
L = B['pink']['length_m']; cols = ['pink', 'blue']
TIPS = {'back': {'pink': P['back'][2][2:], 'blue': P['back'][3][2:]}, 'profile_l': {'pink': P['profile_l'][2][2:]}}
VW = [('front', 1.), ('back', 1.), ('profile_l', 1.), ('high_front', .5)]
CAMS = {v: cams.cam('head_' + v) for v, _ in VW}
def img_cost(caps, col, d):
    c = 0
    for v, w in VW:
        uv = CAMS[v].project(caps)[0]; t = P[v][OWN[v][col][0]][:2]; c = c + w * (((uv - t) / 32) ** 2).sum(1)
    tips = caps + L * d
    for v, tt in TIPS.items():
        if col in tt: uv = cams.cam('head_' + v).project(tips)[0]; c = c + .8 * (((uv - tt[col]) / 32) ** 2).sum(1)
    return c
best = {}
for col in cols:
    d = np.array(B[col]['dir']); c0 = np.array(B[col]['cap'])
    g = np.stack(np.meshgrid(np.arange(-.06, .0601, .004), np.arange(-.08, .0201, .004), np.arange(-.08, .0401, .004), indexing='ij'), -1).reshape(-1, 3)
    caps = c0 + g; ic = img_cost(caps, col, d); order = np.argsort(ic)[:int(__import__('os').environ.get('NTRY', 3000))]; cand = []
    for st in range(0, len(order), 12):
        idx = order[st:st + 12]; cs = caps[idx]
        loc, ri, _ = hair.ray.intersects_location(cs, np.tile(d, (len(cs), 1)))
        for k, i in enumerate(idx):
            hits = np.sort((loc[ri == k] - cs[k]) @ d); hits = hits[(hits > 0) & (hits < L + .1)]
            if len(hits) < 2: continue
            tin, tout = hits[0], hits[-1]; tipout = L - tout
            if not (.045 < tin < .13 and tout - tin > .07 and .008 < tipout < .045): continue
            pts = cs[k] + np.linspace(0, L, 49)[:, None] * d; dist, nn = skull.query(pts)
            sd = dist * np.sign(((pts - S[nn]) * SN[nn]).sum(1))
            if sd.min() < CLR: continue
            kl, _, _ = knotm.ray.intersects_location([cs[k]], [d]); kh = np.sort((kl - cs[k]) @ d) if len(kl) else np.array([])
            kocc = (kh[-1] - kh[0]) if len(kh) >= 2 else 0.
            if kocc < KMIN: continue
            # closest approach of the axis to the knot centre
            tc = (KC - cs[k]) @ d; dk = np.linalg.norm(cs[k] + tc * d - KC)
            cand.append((ic[i] + ((tipout - .02) / .02) ** 2 + (dk / .02) ** 2, cs[k], hits))
    cand.sort(key=lambda e: e[0]); best[col] = (d, cand[:400]); print(col, 'candidates', len(cand), 'best img cost', cand[0][0] if cand else None, flush=True)
dp, cp_ = best['pink']; db, cb_ = best['blue']; sol = None
for a in cp_:
    if sol and a[0] > sol[0]: break
    for b in cb_:
        cost = a[0] + b[0]
        if sol and cost > sol[0]: break
        s = np.linalg.lstsq(np.array([dp, -db]).T, b[1] - a[1], rcond=None)[0]
        gap = np.linalg.norm(a[1] + s[0] * dp - b[1] - s[1] * db)
        if gap < GAP or gap > .035: continue
        if not all(0 < sj < L and (e[2] < sj).sum() % 2 == 1 for sj, e in zip(s, [a, b])): continue   # crossing inside hair (ray parity)
        cost += ((gap - GAP - .003) / .01) ** 2
        cm = (a[1] + s[0] * dp + b[1] + s[1] * db) / 2; cost += (np.linalg.norm(cm - KC) / .02) ** 2
        if sol is None or cost < sol[0]: sol = (cost, a, b, gap, s)
if sol is None: raise SystemExit('no feasible pair')
cost, a, b, gap, s = sol; ans = {'axis_gap_mm': gap * 1000, 'cost': cost}
for j, (col, e, d) in enumerate(zip(cols, (a, b), (dp, db))):
    cap = e[1]; hits = e[2]; pts = cap + np.linspace(0, L, 121)[:, None] * d
    cpt, dist, tr = trimesh.proximity.closest_point(head, pts); clr = np.min(np.sign(((pts - cpt) * head.face_normals[tr]).sum(1)) * dist)
    pairs = hits[:len(hits) // 2 * 2].reshape(-1, 2)
    ans[col] = dict(scale=B[col]['scale'], width=width, cap=cap.tolist(), tip=(cap + L * d).tolist(), dir=d.tolist(), length_m=L,
                    first_hit_m=float(hits[0]), last_hit_m=float(hits[-1]), tip_out_mm=1000 * (L - hits[-1]), span_in_hair_mm=1000 * (hits[-1] - hits[0]),
                    occupied_mm=float(1000 * np.diff(pairs, axis=1).sum()), cross_at_m=float(s[j]), cross_xyz=(cap + s[j] * d).tolist(),
                    cross_inside=bool((hits < s[j]).sum() % 2), axis_skull_clear_mm=1000 * clr, surface_skull_clear_mm=1000 * (clr - R), ray_hits_m=hits.tolist())
json.dump(ans, open(out, 'w'), indent=1); print(json.dumps({k: (v if not isinstance(v, dict) else {kk: v[kk] for kk in ('cap', 'tip_out_mm', 'span_in_hair_mm', 'axis_skull_clear_mm', 'first_hit_m')}) for k, v in ans.items()}, indent=1))
