"""r4_jaw.py DUMP_DIR OUT.npz [cfg json]: re-hinge every Faceit shape key's jaw motion about an anatomical jaw pivot.
Diagnosis (r4_jawdiag): Faceit's jaw_master pivot landed 1 cm behind the face surface at nose-base height (y -0.009, z 1.390),
so jawOpen swings the chin straight BACK into the neck (chin +20 mm back, ~0 down) = Jade's "chin missing".
Fix, per key K (Head, Teeth.L, Tongue; keys keep their names): per-vertex jaw-follow weight w (least-squares from jawOpen
against the old hinge, smoothed); jaw angle th_K fitted on full-weight verts; delta_K' = delta_K - w*rot_old(th_K) +
w*rot_new(th_K * gain) with the new virtual hinge low behind the cheek (TMJ + glide), so the chin goes down and a little back
and the lower lip follows. Writes OUT.npz with '<obj>|<key>' world coords for r4_render.py + a report json."""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(__file__)); from r4_lib import load_dump
D, OUTP = sys.argv[1], sys.argv[2]; C = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
OLD = np.array(C.get('old', [-0.0155, 1.3913])); NEW = np.array(C.get('new', [0.020, 1.385])); GAIN = C.get('gain', 0.62)
def rot(P, c, th):
    """rotate (y,z) of P about x-parallel axis through (y,z)=c by th (positive = chin down = front moves down)"""
    q = P[:, 1:] - c; ct, st = np.cos(th), np.sin(th)
    # front is -y; opening: a point in front of the pivot (q_y<0) moves down (dz<0): z' = ... rotate so (-1,0)->(-cos,-sin)
    y = q[:, 0] * ct - q[:, 1] * st * -1; z = q[:, 1] * ct + q[:, 0] * st
    out = P.copy(); out[:, 1] = y + c[0]; out[:, 2] = z + c[1]; return out
h = load_dump(os.path.join(D, 'dump_Head.npz')); B = h['sk_Basis']; Jo = h['sk_jawOpen']
# fit old angle sign/size on the chin (largest movers)
d = Jo - B; mag = np.linalg.norm(d, axis=1); top = mag > 0.9 * mag.max()
ths = np.radians(np.linspace(-40, 40, 801))
err = [np.linalg.norm(rot(B[top], OLD, t) - Jo[top]) for t in ths]; TH_OLD = ths[int(np.argmin(err))]
print('old jawOpen angle deg', round(np.degrees(TH_OLD), 2))
def weights(Bm, Jm, th):
    r = rot(Bm, OLD, th) - Bm; dd = Jm - Bm
    w = (dd * r).sum(1) / np.maximum((r * r).sum(1), 1e-12); rel = np.linalg.norm(r, axis=1) > 0.002
    return np.clip(np.where(rel, w, 0), 0, 1), rel
w, rel = weights(B, Jo, TH_OLD)
# smooth w over the mesh (edge graph), keeping reliable verts anchored
import scipy.sparse as sp
E = set()
for t in h['Tv']:
    for a, b in ((0, 1), (1, 2), (2, 0)): E.add((min(t[a], t[b]), max(t[a], t[b])))
E = np.array(sorted(E)); n = len(B)
A = sp.coo_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), shape=(n, n)).tocsr()
deg = np.asarray(A.sum(1)).ravel()
for it in range(C.get('smooth_it', 6)):
    avg = (A @ w) / np.maximum(deg, 1); w = np.where(rel, 0.6 * w + 0.4 * avg, avg)
# rotation weight for the NEW hinge: harmonic fill between anchors (jaw-rigid verts = 1; still verts / low neck = 0), so the
# under-chin skin stretches smoothly towards the throat instead of creasing
w_est = w.copy()
one = w_est > C.get('one', 0.9); zero = ((w_est < 0.03) & (mag < 0.001)) | (B[:, 2] < C.get('neck_z', 1.300))
fixed = one | zero; free = ~fixed
L = sp.diags(deg) - A
x = np.where(one, 1.0, 0.0)
from scipy.sparse.linalg import spsolve
Lff = L[free][:, free]; rhs = -L[free][:, fixed] @ x[fixed]
x[free] = spsolve(Lff.tocsc(), rhs); w_h = np.clip(x, 0, 1)
# use the harmonic weight only under the chin / on the throat (below the jaw line, behind the chin front); elsewhere keep the
# measured weight (spreading up the cheeks made a fold along the jaw)
cz_ = C.get('under_z', 1.347); feather = np.clip((cz_ - B[:, 2]) / 0.006, 0, 1) * np.clip((B[:, 1] - C.get('under_y', -0.035)) / 0.006, 0, 1)
w_rot = np.maximum(w_est, w_h * feather)
def fit_th(Bm, Km, wm, sel):
    if sel.sum() < 3: return 0.0
    e = [np.linalg.norm(Bm[sel] + wm[sel, None] * (rot(Bm[sel], OLD, t) - Bm[sel]) - Km[sel]) for t in ths]
    return ths[int(np.argmin(e))]
out = {}; rep = {'th_old_jawOpen_deg': float(np.degrees(TH_OLD)), 'old_hinge_yz': OLD.tolist(), 'new_hinge_yz': NEW.tolist(), 'gain': GAIN, 'keys': {}}
chin = (w > 0.95) & (B[:, 2] < 1.355)
keys = [k[3:] for k in h if k.startswith('sk_') and k != 'sk_Basis']
TH = {}
SKIP = set(C.get('skip', ['jawForward', 'jawLeft', 'jawRight']))
for k in keys:
    K = h['sk_' + k]; th = fit_th(B, K, w, chin); TH[k] = th
    if k in SKIP or th > -np.radians(1.0): TH[k] = 0.0; out[f'Head|{k}'] = K; continue
    if abs(th) < np.radians(0.3): out[f'Head|{k}'] = K; continue
    newK = K - w_est[:, None] * (rot(B, OLD, th) - B) + w_rot[:, None] * (rot(B, NEW, th * GAIN) - B)
    out[f'Head|{k}'] = newK; rep['keys'][k] = round(float(np.degrees(th)), 2)
# lower teeth + tongue: rigid jaw followers (w = 1 for Teeth.L; Tongue uses its own fit per key)
for on in ('Teeth.L', 'Tongue'):
    p = os.path.join(D, f'dump_{on}.npz')
    if not os.path.exists(p): continue
    o = load_dump(p); Bo = o['sk_Basis']
    for k in keys:
        if f'sk_{k}' not in o: continue
        K = o['sk_' + k]; th = TH.get(k, 0)
        if abs(th) < np.radians(0.3): out[f'{on}|{k}'] = K; continue
        wo = np.ones(len(Bo)) if on == 'Teeth.L' else np.clip(weights(Bo, o['sk_jawOpen'], TH_OLD)[0], 0, 1)
        out[f'{on}|{k}'] = K - wo[:, None] * (rot(Bo, OLD, th) - Bo) + wo[:, None] * (rot(Bo, NEW, th * GAIN) - Bo)
np.savez_compressed(OUTP, **out); np.save(OUTP.replace('.npz', '_w.npy'), np.c_[w_est, w_rot])
json.dump(rep, open(OUTP.replace('.npz', '.json'), 'w'), indent=1); print('JAW keys re-hinged', len(rep['keys']), list(rep['keys'].items())[:12])
