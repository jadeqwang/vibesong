"""Bun c pencil fit v2: each pencil = line from a cap point (searched around the cap triangulated from the painted caps in front/back/
profile_l) through a point in the knot core (searched in a box round the knot centre). Hard constraints: axis passes <= CORE m from the
knot centre, axis-to-skull clearance >= r+6 mm, cap clear of the hair (first hit 45..130 mm), tip exits the hair by 8..45 mm, crossing
inside hair, pencil-pencil axis gap >= 2r+2 mm. Cost: cap reprojection + projected angle vs v5 (front, back, profile_l) + painted back tips.
usage: fit_c2.py HAIR.npz PENS_b.json OUT.json [width]"""
import sys, os, json, numpy as np, trimesh
from scipy.spatial import cKDTree
from scipy.optimize import least_squares
from lib3d import cams, CORE, GLB, load_mesh, ROOT, raster
import cv2
from pencil_fit import OWN
hp, pb, out = sys.argv[1:4]; width = float(sys.argv[4]) if len(sys.argv) > 4 else 1.4
P = json.load(open(ROOT + '/work/jade_bun/v5/pencils.json')); B = json.load(open(pb))
h = np.load(hp); hair = trimesh.Trimesh(h['V'], h['F'], process=False)
kf = h['F'][h['region'][h['F'][:, 0]] == 4]; KC = h['V'][np.unique(kf)].mean(0)
_kj = json.load(open(hp.replace('.npz', '_knot.json'))); _t = np.radians(_kj['tilt']); KA = np.array([0, np.sin(_t), -np.cos(_t)])   # knot axis (outward)
AXOFF = float(os.environ.get('AXOFF', 1.)); OCC = float(os.environ.get('OCC', .6))
knotm = trimesh.Trimesh(h['V'], kf, process=False); BZ = cams.cam('head_back').z
def occluded(cap, d):
    kl, _, _ = knotm.ray.intersects_location([cap], [d])
    if len(kl) < 2: return 0., 0.
    kh = np.sort((kl - cap) @ d); a0, a1 = kh[0] + .01, kh[-1] - .01
    if a1 <= a0: return 0., kh[-1] - kh[0]
    pts = cap + np.linspace(a0, a1, 7)[:, None] * d + BZ * (R + .001)   # camera-facing surface of the shaft
    _, ri, _ = knotm.ray.intersects_location(pts, np.tile(BZ, (7, 1)))
    return len(np.unique(ri)) / 7., kh[-1] - kh[0]
bv, bf = load_mesh(GLB(CORE), 'Body'); bf = bf[bv[bf][:, :, 1].min(1) > 1.25]; head = trimesh.Trimesh(bv, bf, process=False)
tri = bv[bf]; longest = np.linalg.norm(tri - np.roll(tri, 1, axis=1), axis=2).max(1); sub = np.maximum(1, np.ceil(longest / .002).astype(int)); pcs = []; nrm = []
for n in np.unique(sub):
    q = tri[sub == n]; nn = head.face_normals[sub == n]
    for i in range(n + 1):
        for j in range(n + 1 - i): pcs.append(q[:, 0] + (q[:, 1] - q[:, 0]) * i / n + (q[:, 2] - q[:, 0]) * j / n); nrm.append(nn)
S = np.concatenate(pcs); SN = np.concatenate(nrm); skull = cKDTree(S)
R = .004 * 1.25 * width; CLR = R + .006; GAP = 2 * R + .002; CORE_R = float(os.environ.get('CORE', .022))
L = B['pink']['length_m']; cols = ['pink', 'blue']; VW = ['front', 'back', 'profile_l']; CAMS = {v: cams.cam('head_' + v) for v in VW + ['high_front']}
TIPS = {'pink': P['back'][2][2:], 'blue': P['back'][3][2:]}
def ang(uv0, uv1): return np.degrees(np.arctan2(uv1[..., 0] - uv0[..., 0], uv1[..., 1] - uv0[..., 1]))
def tri_cap(col):
    f = lambda X: np.concatenate([(CAMS[v].project(X[None])[0][0] - P[v][OWN[v][col][0]][:2]) for v in VW])
    return least_squares(f, np.array(B[col]['cap'])).x
# Penalize low profile caps relative to the seated knot. Keep every c2
# feasibility test and the original painted positions and angles in the cost.
profile_cams = [cams.cam('head_profile_'+side) for side in ('l','r')]
knot_tops = [cam.project(h['V'])[0][:,1].min() for cam in profile_cams]

clear_fields=[]
for view in ('head_profile_l','head_profile_r'):
    silhouette=raster([(h['V'],h['F'],1)],view)>0
    clear_fields.append(cv2.distanceTransform((~silhouette).astype(np.uint8),cv2.DIST_L2,5))

def cost(caps, ds, col):
    c = 0
    for v in VW:
        cam = CAMS[v]; u0 = cam.project(caps)[0]; u1 = cam.project(caps + .1 * ds)[0]; pc = P[v][OWN[v][col][0]]
        c = c + (((u0 - pc[:2]) / 32) ** 2).sum(1) + ((ang(u0, u1) - ang(np.array(pc[:2], float), np.array(pc[2:], float))) / 6) ** 2
    for cam, top, H, target in zip(profile_cams, knot_tops, [617,666], [.099,.140 if col=='blue' else .125]):
        rise = (top-cam.project(caps)[0][:,1])/H
        c += ((rise-target)/(.015 if col=='blue' else .025))**2
    # Give the two shafts opposite slopes and exposed cap separation like the
    # painted profiles. Rigid pencils reverse near/far order between cameras.
    for cam,clear in zip(profile_cams,clear_fields):
        uv = cam.project(caps)[0]
        xy=np.rint(uv).astype(int)
        margin=clear[np.clip(xy[:,1],0,1279),np.clip(xy[:,0],0,1023)]
        c += (np.maximum(49.-margin,0)/5.)**2
        tip = cam.project(caps + .1*ds)[0]
        angle = ang(uv,tip)
        sign = (1 if cam is profile_cams[0] else -1)*(1 if col=='pink' else -1)
        c += ((angle-sign*(19 if col=='pink' else 25))/4.5)**2
    front=CAMS['front'].project(caps)[0]
    goal=np.asarray(P['front'][OWN['front'][col][0]][:2])
    c += ((front[:,0]-goal[0])/16)**2 + ((front[:,1]-192)/15)**2
    ut = CAMS['back'].project(caps + L * ds)[0]; c = c + .7 * (((ut - TIPS[col]) / 40) ** 2).sum(1)
    return c
best = {}
for col in cols:
    c0 = tri_cap(col); print(col, 'triangulated cap', c0.round(3), flush=True)
    rng = np.random.default_rng(307 if col=='pink' else 310)
    n = 220000
    caps = c0 + rng.uniform([-.020,.006,-.029],[.022,.044,.025],size=(n,3))
    thr = KC + rng.uniform(-.020,.020,size=(n,3))
    ds = thr-caps
    ds /= np.linalg.norm(ds,axis=1)[:,None]
    front_y=CAMS['front'].project(caps)[0][:,1]
    ok = (ds[:,1]<-.3)&(front_y>=150)&(front_y<=210)
    tc = ((KC - caps) * ds).sum(1); qk = caps + tc[:, None] * ds; dk = np.linalg.norm(qk - KC, axis=1); ok &= dk < CORE_R; ok &= ((qk - KC) @ KA) <= AXOFF
    ic = np.where(ok, cost(caps, ds, col) + (dk / .015) ** 2, np.inf); order = np.argsort(ic)[:int(os.environ.get('NTRY', 2500))]
    order = order[np.isfinite(ic[order])]; cand = []
    for st in range(0, len(order), 12):
        idx = order[st:st + 12]; cs = caps[idx]; dd = ds[idx]
        loc, ri, _ = hair.ray.intersects_location(cs, dd)
        for k, i in enumerate(idx):
            hits = np.sort((loc[ri == k] - cs[k]) @ dd[k]); hits = hits[(hits > 0) & (hits < L + .1)]
            if len(hits) < 2: continue
            tin, tout = hits[0], hits[-1]; tipout = L - tout
            if not (.045 < tin < .13 and tout - tin > .07 and .016 < tipout < .045): continue
            pts = cs[k] + np.linspace(0, L, 49)[:, None] * dd[k]; dist, nn = skull.query(pts)
            if (dist * np.sign(((pts - S[nn]) * SN[nn]).sum(1))).min() < CLR: continue
            occ, kocc = occluded(cs[k], dd[k])
            if occ < OCC or kocc < .04: continue
            tip = cs[k] + L*dd[k]
            if hair.ray.intersects_any(tip[None],BZ[None])[0]: continue
            cand.append((ic[i] + ((tipout - .025) / .010) ** 2 + 2 * (1 - occ), cs[k], hits, dd[k]))
        if len(cand) > 1200: break
    cand.sort(key=lambda e: e[0]); best[col] = cand[:1200]; print(col, 'candidates', len(cand), 'best', cand[0][0] if cand else None, flush=True)
sol = None; why = {'gap_small': 0, 'gap_big': 0, 'parity': 0}
for a in best['pink']:
    if sol and a[0] > sol[0]: break
    for b in best['blue']:
        cst = a[0] + b[0]
        if sol and cst > sol[0]: break
        front_rows=CAMS['front'].project(np.array([a[1],b[1]]))[0][:,1]
        if abs(front_rows[0]-front_rows[1])>17: continue
        cst += ((front_rows.mean()-184)/14)**2
        dp, db = a[3], b[3]; s = np.linalg.lstsq(np.array([dp, -db]).T, b[1] - a[1], rcond=None)[0]
        gap = np.linalg.norm(a[1] + s[0] * dp - b[1] - s[1] * db)
        if gap < GAP: why['gap_small'] += 1; continue
        if gap > .023: why['gap_big'] += 1; continue
        cm = (a[1] + s[0] * dp + b[1] + s[1] * db) / 2
        if not (all(0 < sj < L for sj in s) and np.linalg.norm(cm - KC) < .035): why['parity'] += 1; continue   # crossing hidden inside the knot volume
        cst += ((gap - GAP) / .0025) ** 2
        # In each profile the lines must visually cross inside the bun.
        valid = True
        for cam in profile_cams:
            proj = np.array([cam.x,cam.y])
            ap,ab=proj@dp,proj@db
            projected_cosine=ap@ab/(np.linalg.norm(ap)*np.linalg.norm(ab))
            if projected_cosine>np.cos(np.deg2rad(37.)):
                valid = False
                break
            ss = np.linalg.solve(proj@np.array([dp,-db]).T,proj@(b[1]-a[1]))
            if np.any(ss<.060) or np.any(ss>L-.035) or np.linalg.norm(proj@(a[1]+ss[0]*dp-KC))>.033:
                valid = False
                break
        if not valid: continue
        if sol is None or cst < sol[0]: sol = (cst, a, b, gap, s)
print('rejections', why)
if sol is None: raise SystemExit('no feasible pair')
cst, a, b, gap, s = sol; ans = {'axis_gap_mm': gap * 1000, 'cost': cst, 'knot_centre': KC.tolist()}
for j, (col, e) in enumerate(zip(cols, (a, b))):
    cap = e[1]; hits = e[2]; d = e[3]; pts = cap + np.linspace(0, L, 121)[:, None] * d
    cpt, dist, tr = trimesh.proximity.closest_point(head, pts); clr = np.min(np.sign(((pts - cpt) * head.face_normals[tr]).sum(1)) * dist)
    pairs = hits[:len(hits) // 2 * 2].reshape(-1, 2); tc = (KC - cap) @ d
    ans[col] = dict(scale=B[col]['scale'], width=width, cap=cap.tolist(), tip=(cap + L * d).tolist(), dir=d.tolist(), length_m=L,
                    first_hit_m=float(hits[0]), last_hit_m=float(hits[-1]), tip_out_mm=1000 * (L - hits[-1]), span_in_hair_mm=1000 * (hits[-1] - hits[0]),
                    occupied_mm=float(1000 * np.diff(pairs, axis=1).sum()), cross_at_m=float(s[j]), cross_xyz=(cap + s[j] * d).tolist(),
                    cross_inside=bool((hits < s[j]).sum() % 2), axis_skull_clear_mm=1000 * clr, surface_skull_clear_mm=1000 * (clr - R),
                    axis_to_knot_centre_mm=1000 * float(np.linalg.norm(cap + tc * d - KC)), ray_hits_m=hits.tolist())
json.dump(ans, open(out, 'w'), indent=1)
print(json.dumps({k: (v if not isinstance(v, dict) else {kk: v[kk] for kk in ('tip_out_mm', 'span_in_hair_mm', 'axis_skull_clear_mm', 'first_hit_m', 'axis_to_knot_centre_mm')}) for k, v in ans.items() if k != 'knot_centre'}, indent=1))
