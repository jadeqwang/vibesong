# eyekeys20.py TAG [keys=x_smile,x_sing] [rx=0.026 ry=0.019 fade=0.009] [lower=0 | lower_x_sing=1.0] : r20 merge. The fitted whole-face expression keys carry 2-3.5 mm of lid motion round the eyes
# (fit residue: the eye region of the smile / sing drawings is the neutral eye). Up to r19 the opaque front eye card hid it; with the r20 eye cards (hole over the real eyeball) the
# moving card rim uncovered eyeball white over the outer lash line (white flaps in smile / sing). The deltas of the listed keys are damped to zero inside an ellipse round each
# eye centre (smooth fade outside), so lids and eye cards keep the authored neutral eye. lower=K keeps K x the delta below the eye centre (smile squint), 0..1.
# Edits build/TAG_xkeys.npz (backup TAG_xkeys_preeye.npz; always restarts from it). Run in prep, after tools/mouth20.py.
import sys, os, shutil, numpy as np
W15 = '/home/jade/Documents/vibesong/work/jade_r15'; TAG = sys.argv[1]; A = dict(a.split('=') for a in sys.argv[2:] if '=' in a)
KEYS = A.get('keys', 'x_smile,x_sing').split(','); RX, RY, FD, LOW = float(A.get('rx', 0.026)), float(A.get('ry', 0.019)), float(A.get('fade', 0.009)), float(A.get('lower', 0.0))
xp = f'{W15}/build/{TAG}_xkeys.npz'; xb = xp.replace('_xkeys.npz', '_xkeys_preeye.npz')
if not os.path.exists(xb): shutil.copy(xp, xb)
xk = dict(np.load(xb)); st = np.load(f'{W15}/build/{TAG}_fit.npz'); Vb = st['Vb'].astype(np.float64); ec = st['ec']; T2 = []
for e in ec:
    d = Vb - e; q = np.sqrt((d[:, 0] / RX) ** 2 + (d[:, 1] / RY) ** 2); t = np.clip((q - 1.0) / (FD / RY), 0, 1); t = t * t * (3 - 2 * t)   # 0 inside the ellipse .. 1 outside
    t = np.where(d[:, 2] > -0.03, t, 1.0)   # front of the head only
    T2.append((t, np.clip((-d[:, 1] - 0.001) / 0.004, 0, 1)))
for k in KEYS:
    low = float(A.get('lower_' + k, {'x_sing': 1.0}.get(k, LOW))); keep = np.ones(len(Vb))   # default: smile fully damped (a kept lower-lid squint tore skin flakes over the card rim), sing keeps its lower lid
    for t, lo in T2: keep = np.minimum(keep, np.maximum(t, low * lo))
    d0 = xk[k]; m = keep < 0.999; mv = np.linalg.norm(d0[m], axis=1) * 1000; xk[k] = (d0 * keep[:, None]).astype(d0.dtype)
    print(f'EYEKEYS20 {TAG} {k}: verts damped {int(m.sum())} delta mm before p50 {np.median(mv):.2f} max {mv.max():.2f} after max {np.linalg.norm(xk[k][m], axis=1).max() * 1000:.2f}')
np.savez(xp, **xk)
