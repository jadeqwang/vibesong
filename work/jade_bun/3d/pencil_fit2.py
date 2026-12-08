"""Second pencil fit: the v5 drawings + the real 3D bun.
Per pencil 5 DOF (cap xyz, direction yaw/pitch), real length 0.194 m. Cost:
 - 2D: same residuals as pencil_fit.py (caps + line through the drawn pieces) in front/back/profile_l/profile_r, px;
 - tip shows: the last hair-surface hit along the pencil (ray cast on the fitted hair) must be >= 12 mm before the tip
   (the sharpened cone pokes out below the bun, as drawn); hinge, 40 px per cm short;
 - held: >= 6 cm of the pencil between its first and last hair hits (inside the hair mass); hinge;
 - clear of the skull by >= 6 mm and of the other pencil by >= 9 mm (axis distance; pencils are 7.9 mm wide).
Writes pencil_fit2.json."""
import sys, json, numpy as np, trimesh
sys.path.insert(0, '.'); from lib3d import *
from pencil_fit import res, OWN, LEN
from scipy.optimize import minimize
hd = np.load('out/hair_fit.npz'); hair = trimesh.Trimesh(hd['V'], hd['F'], process=False)
g = GLB(CORE); BV, BF = load_mesh(g, 'Body'); keep = BV[BF][:, :, 1].min(1) > 1.25; head = trimesh.Trimesh(BV, BF[keep], process=False)
J0 = json.load(open('pencil_fit.json')); FIT = ['front', 'back', 'profile_l']   # profile_r is the mirror of profile_l (2D-inconsistent X tilt); BUN_RANGE: pencils from front + profile_l
def unpack(x): C = x[:3]; yaw, pit = x[3:5]; d = np.array([np.cos(pit) * np.sin(yaw), -np.sin(pit), np.cos(pit) * np.cos(yaw)]); return C, d
def pack(C, d): pit = np.arcsin(-d[1]); yaw = np.arctan2(d[0], d[2]); return np.r_[C, yaw, pit]
def hits(C, d):
    loc, _, _ = hair.ray.intersects_location([C - d * 0.03], [d], multiple_hits=True)
    t = np.sort((loc - C) @ d) if len(loc) else np.array([]); return t[(t > -0.03) & (t < LEN + 0.05)]
def skull(C, d):
    P = C + np.linspace(0, LEN, 25)[:, None] * d; cp, dist, tri = trimesh.proximity.closest_point(head, P)
    s = np.sign(((P - cp) * head.face_normals[tri]).sum(1)); return (s * dist).min()
def segdist(a, u, b, v):
    best = 9
    for s in np.linspace(0, LEN, 40):
        p = a + u * s; t = np.clip((p - b) @ v, 0, LEN); best = min(best, np.linalg.norm(p - (b + v * t)))
    return best
def terms(C, d, col):
    r = res(np.r_[C, d], col, FIT); t = hits(C, d)
    t_exit = t.max() if len(t) else 0; t_in = t.min() if len(t) else LEN
    tip = max(0, (t_exit + 0.012) - LEN) * 20000        # px-equivalent: 40 px per cm short
    held = max(0, 0.06 - (t_exit - t_in)) * 4000
    sk = max(0, 0.006 - skull(C, d)) * 8000
    return r, tip, held, sk, t_in, t_exit
def cost(x):
    tot = 0; Cs = {}
    for i, col in enumerate(('pink', 'blue')):
        C, d = unpack(x[5 * i:5 * i + 5]); Cs[col] = (C, d); r, tip, held, sk, _, _ = terms(C, d, col)
        tot += (r ** 2).sum() + tip ** 2 + held ** 2 + sk ** 2
    gap = segdist(*Cs['pink'], *Cs['blue']); tot += (max(0, 0.009 - gap) * 40000) ** 2
    return tot
import os
x0 = np.r_[pack(np.array(J0['pink']['cap']), np.array(J0['pink']['dir'])), pack(np.array(J0['blue']['cap']), np.array(J0['blue']['dir']))]
if os.path.exists('pencil_fit2.json'):
    J1 = json.load(open('pencil_fit2.json')); x0 = np.r_[pack(np.array(J1['pink']['cap']), np.array(J1['pink']['dir'])), pack(np.array(J1['blue']['cap']), np.array(J1['blue']['dir']))]
print('cost0', cost(x0))
r = minimize(cost, x0, method='Powell', options=dict(maxiter=6000, xtol=1e-5, ftol=1e-6)); x = r.x
print('cost', r.fun)
out = {}
for i, col in enumerate(('pink', 'blue')):
    C, d = unpack(x[5 * i:5 * i + 5]); rr, tip, held, sk, t_in, t_exit = terms(C, d, col)
    out[col] = dict(cap=C.round(4).tolist(), dir=d.round(4).tolist(), tip=(C + d * LEN).round(4).tolist(), deg_from_vertical=round(float(np.degrees(np.arccos(-d[1]))), 1),
                    hair_entry_m=round(float(t_in), 4), hair_exit_m=round(float(t_exit), 4), tip_out_mm=round(float((LEN - t_exit) * 1000), 1), in_hair_mm=round(float((t_exit - t_in) * 1000), 1),
                    skull_clear_mm=round(float(skull(C, d) * 1000), 1), rms_px={v: round(float(np.sqrt(np.mean(res(np.r_[C, d], col, [v]) ** 2))), 1) for v in OWN})
    print(col, out[col])
out['pencil_gap_mm'] = round(float(segdist(*unpack(x[:5]), *unpack(x[5:])) * 1000), 1)
out['hair_top_y'] = float(hd['V'][:, 1].max()); print('gap', out['pencil_gap_mm'])
json.dump(out, open('pencil_fit2.json', 'w'), indent=1)
