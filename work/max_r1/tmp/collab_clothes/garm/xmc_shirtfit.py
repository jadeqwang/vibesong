# Shirt edits in the rest (T) pose after transfer: (1) sleeves rolled to mid-forearm: the sleeve past the cut folds back over
# itself as a ~2-turn roll band (folded faces re-wound so they face out), (2) shoulders built out to the drawing
# (radial bump around the upper arm, peak at the deltoid), (3) optional hem shift.  usage: xmc_shirtfit.py IN.npz OUT.npz [k=v ...]
import sys, json, numpy as np
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/cam'); import xmc_cam_solve as cs
IN, OUT = sys.argv[1], sys.argv[2]
P = dict(jk=0.0075, jh=0.0175, cut=0.48, roll_len=0.055, roll_thick=0.008, sh_out=0.025, sh_peak=0.17, sh_in=0.09, sh_end=0.32)
for kv in sys.argv[3:]: k, v = kv.split('='); P[k] = float(v)
S = dict(np.load(IN, allow_pickle=True)); X = S['X'].copy(); lab = S['lab']; SF = list(S['SF'])
shirt = int(np.argmax([X[lab == c, 2].mean() for c in range(lab.max() + 1)])); sh = lab == shirt
H = cs.Z['H']; bi = cs.bi
out = {}
for sd, sg in (('Left', 1), ('Right', -1)):
    a = H[bi[sd + 'Arm']]; e = H[bi[sd + 'ForeArm']]; w = H[bi[sd + 'Hand']]
    xe, xw = abs(e[0]), abs(w[0]); xc = xe + P['cut'] * (xw - xe)
    m = sh & (np.sign(X[:, 0]) == sg) & (np.abs(X[:, 0]) > 0.15)
    # arm axis (T-pose: along x), radial offsets in the y-z plane about the axis line through e/w
    def axis_yz(x):
        t = np.clip((x - abs(a[0])) / (xw - abs(a[0])), 0, 1)[:, None]; return (a[[1, 2]] * (1 - t) + w[[1, 2]] * t)
    ax = np.abs(X[:, 0])
    # (2) shoulder build-out: radial bump
    b = np.zeros(len(X))
    up = (ax >= P['sh_in']) & (ax <= P['sh_peak']); dn = (ax > P['sh_peak']) & (ax <= P['sh_end'])
    b[up] = (ax[up] - P['sh_in']) / (P['sh_peak'] - P['sh_in']); b[dn] = 1 - (ax[dn] - P['sh_peak']) / (P['sh_end'] - P['sh_peak'])
    b = np.clip(b, 0, 1); b = b * b * (3 - 2 * b)
    mm = sh & (np.sign(X[:, 0]) == sg) & (b > 0)
    c = axis_yz(ax[mm]); r = X[mm][:, [1, 2]] - c; rn = np.linalg.norm(r, axis=1, keepdims=True)
    # outward = radial, but on the torso side (ax < shoulder joint) push only up/out (z) so the chest isn't inflated
    X[np.flatnonzero(mm)[:, None], [1, 2]] += (r / np.maximum(rn, 1e-6)) * (P['sh_out'] * b[mm])[:, None]
    # (1) roll: fold the sleeve beyond the cut back over itself
    past = m & (ax > xc)
    L = ax[past] - xc; Lmax = max(L.max(), 1e-6)
    newx = xc - L / Lmax * P['roll_len']
    c = axis_yz(ax[past]); r = X[past][:, [1, 2]] - c; rn = np.linalg.norm(r, axis=1, keepdims=True)
    cn = axis_yz(newx)
    X[np.flatnonzero(past), 0] = sg * newx
    X[np.flatnonzero(past)[:, None], [1, 2]] = cn + r / np.maximum(rn, 1e-6) * (rn + P['roll_thick'])
    # the band under the roll gets a slight bulge too (two turns of fabric)
    band = m & (ax <= xc) & (ax > xc - P['roll_len'])
    c = axis_yz(ax[band]); r = X[band][:, [1, 2]] - c; rn = np.linalg.norm(r, axis=1, keepdims=True)
    X[np.flatnonzero(band)[:, None], [1, 2]] = c + r / np.maximum(rn, 1e-6) * (rn + 0.5 * P['roll_thick'])
    out[sd] = dict(x_cut=round(float(xc), 3), folded=int(past.sum()), band=int(band.sum()), shoulder=int(mm.sum()))
    S.setdefault('folded', np.zeros(len(X), bool)); S['folded'] = S['folded'] | past
# (4) jeans: straight leg as drawn: widen each leg laterally (x only; the side view already matches) from 0 at the crotch
# to +jk per side at the knee and +jh per side at the hem
jn = lab != shirt
for sd, sg in (('Left', 1), ('Right', -1)):
    u = H[bi[sd + 'UpLeg']]; k = H[bi[sd + 'Leg']]; f = H[bi[sd + 'Foot']]
    m = jn & (np.sign(X[:, 0]) == sg) & (X[:, 2] < u[2] - 0.05)
    z = X[m, 2]
    amt = np.where(z > k[2], P['jk'] * (u[2] - 0.05 - z) / (u[2] - 0.05 - k[2]), P['jk'] + (P['jh'] - P['jk']) * (k[2] - z) / (k[2] - f[2]))
    cx = np.interp(z, [f[2], k[2], u[2]], [f[0], k[0], u[0]])
    d = X[m, 0] - cx; X[np.flatnonzero(m), 0] += np.sign(d) * np.clip(np.abs(d) / 0.05, 0, 1) * amt
    out[sd + '_jeans'] = int(m.sum())
# re-wind faces lying wholly in the folded part (they were mirrored along the arm)
fold = S['folded']; SF2 = [list(f)[::-1] if fold[list(f)].all() else list(f) for f in SF]
S['X'] = X; S['SF'] = np.array(SF2, dtype=object); S['fit_params'] = json.dumps(P)
np.savez(OUT, **S); print('SHIRTFIT', out)
