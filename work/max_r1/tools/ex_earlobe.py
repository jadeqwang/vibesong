# ex_earlobe.py SRC DST [k=v ..] : r5 ex (EARX5). Smooth-field reshape of Max's MakeHuman ear towards the drawn round C ear (Jade: the ear matches the FRONT drawing).
# The MH ear's lobe is a pointed tail hanging 3-6 mm below the drawn round lobe (r5/er probes). Here the lower part of each ear is lifted by a smooth
# vertical field (lift * smoothstep of depth below ycut, Gaussian-smoothed over 3D with sigma SIG), so the lobe shortens and blunts without folding;
# optional 'tuck' pulls the lowest lobe point in towards the head (x) so it does not stick out as a tail in front view.
# The field is weighted by w_ears (root ring fades via the Gaussian spread), so the attachment stays continuous. Edits Vb (rigidly carried into every shape key by apply_fit).
# SRC/DST tags: reads build/SRC_fit.npz, writes build/DST_fit.npz (SRC == DST: in place, backup TAG_fit_prelobe.npz once).
# k=v: lift=0.004 (m, at the bottom) cut=0.40 (fraction of ear height from the bottom where lifting starts) sig=0.004 pw=1.0 tuck=0 (m, x inward at bottom) rings=3
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
import numpy as np, geoclean
W15 = '/home/jade/Documents/vibesong/work/max_r1'
SRC, DST = sys.argv[1], sys.argv[2]; Aa = dict(a.split('=') for a in sys.argv[3:] if '=' in a); g = lambda k, d: float(Aa.get(k, os.environ.get('EXLOBE_' + k.upper(), d)))
st = dict(np.load(f'{W15}/build/{SRC}_fit.npz')); V = st['Vb'].astype(np.float64)
V0, tri, A, N0, _sk = geoclean.topo(); used = np.abs(N0).sum(1) > 0
wE = np.clip(np.load(f'{W15}/build/r13d_base.npz', allow_pickle=True)['Body/w_ears'], 0, 1) if 'Body/w_ears' in np.load(f'{W15}/build/r13d_base.npz', allow_pickle=True).files else None
if wE is None:
    from fitlib import Scene; wE = np.clip(Scene(f'{W15}/build/r13d_base.npz').D['Body']['w_ears'], 0, 1)
D = np.zeros_like(V); RG = int(g('rings', 3)); SIG = g('sig', 0.004)
for s in (1, -1):
    ear = (wE > 0.5) & used & (V[:, 0] * s > 0)
    ymin, ymax = V[ear, 1].min(), V[ear, 1].max(); H = ymax - ymin; ycut = ymin + g('cut', 0.40) * H
    t = np.clip((ycut - V[:, 1]) / (ycut - ymin), 0, 1); sm = t * t * (3 - 2 * t); sm = sm ** g('pw', 1.0)
    raw = np.zeros_like(V); w = wE * ear
    raw[:, 1] = g('lift', 0.004) * sm * w
    raw[:, 0] = -s * g('tuck', 0.0) * sm * w
    zone = geoclean.grow(ear, A, RG) & used & (V[:, 0] * s > 0.04); zi = np.nonzero(zone)[0]; ei = np.nonzero(ear)[0]
    P = V[zi]; Q = V[ei]; K = np.exp(-((P[:, None] - Q[None]) ** 2).sum(-1) / (2 * SIG ** 2))   # Gaussian spread of the ear field onto ear + root ring
    num = K @ raw[ei]; den = K.sum(1) + 1e-9
    # normalise against the full neighbourhood (ear + non-ear neighbours count as zero), so the field fades at the root
    Kall = np.exp(-((P[:, None] - V[zi][None]) ** 2).sum(-1) / (2 * SIG ** 2)); den_all = Kall.sum(1) + 1e-9
    num2 = Kall @ (raw[zi]); D[zi] = num2 / den_all[:, None]
    print(f'EXLOBE side {s:+d} ear verts {len(ei)} ear h {H*1000:.1f} mm ycut {ycut:.4f} zone {len(zi)} max mm {np.linalg.norm(D[zi], axis=1).max()*1000:.2f} '
          f'bottom y {ymin:.4f} -> {(V[ear, 1] + D[ear, 1]).min():.4f}', flush=True)
# optional top rounding (round=1): in the profile plane (z, y) about the ear centre, the outline radius R(theta) of the ear (max per bin) is replaced by its
# circular Gaussian blur (rsig deg) in the top sector (|theta - up| < rsec deg): the pointed 'elf' tip comes down, its shoulders fill out; interior scales with r/R.
if g('round', 0) > 0:
    V1 = V + D; D2 = np.zeros_like(V); NB = 90
    for s in (1, -1):
        ear = (wE > 0.5) & used & (V[:, 0] * s > 0); zone = geoclean.grow(ear, A, RG) & used & (V[:, 0] * s > 0.04)
        P = V1[:, [2, 1]]; C = np.array([0.5 * (P[ear, 0].min() + P[ear, 0].max()), 0.5 * (P[ear, 1].min() + P[ear, 1].max())])
        d = P - C; th = np.arctan2(d[:, 1], d[:, 0]); r = np.linalg.norm(d, axis=1); kb = ((th + np.pi) / (2 * np.pi) * NB).astype(int) % NB
        R = np.full(NB, np.nan)
        for i in range(NB):
            m = ear & (kb == i)
            if m.any(): R[i] = r[m].max()
        ok = ~np.isnan(R); idx = np.arange(NB); R = np.interp(idx, idx[ok], R[ok], period=NB)
        sb = g('rsig', 20) / 360 * NB; ker = np.exp(-0.5 * (np.arange(-3 * int(sb + 1), 3 * int(sb + 1) + 1) / sb) ** 2); ker /= ker.sum(); pad = len(ker) // 2
        Rs = np.convolve(np.r_[R[-pad:], R, R[:pad]], ker, 'valid')
        thc = -np.pi + (idx + 0.5) * 2 * np.pi / NB; up = np.degrees(np.abs(np.angle(np.exp(1j * (thc - np.pi / 2)))))
        sec = np.clip((g('rsec', 75) - up) / 20, 0, 1); ratio = 1 + (np.clip(Rs / R, 0.75, 1.3) - 1) * sec * g('round', 1)
        rat = ratio[kb]; Rv = R[kb]; inner = np.clip((r / Rv - 0.3) / 0.4, 0, 1)
        dv = (rat - 1) * inner * wE * ear; D2[:, 2] += d[:, 0] * dv; D2[:, 1] += d[:, 1] * dv
        zi = np.nonzero(zone)[0]; Kall = np.exp(-((V[zi][:, None] - V[zi][None]) ** 2).sum(-1) / (2 * SIG ** 2)); D2[zi] = Kall @ D2[zi] / Kall.sum(1)[:, None]
        top0 = V1[ear, 1].max(); print(f'EXLOBE round side {s:+d} R max {R.max()*1000:.1f} mm -> {(R*ratio).max()*1000:.1f} top y {top0:.4f} -> {(V1[ear,1]+D2[ear,1]).max():.4f} max mm {np.linalg.norm(D2[zi],axis=1).max()*1000:.2f}', flush=True)
    D = D + D2
if SRC == DST and not os.path.exists(f'{W15}/build/{DST}_fit_prelobe.npz'): np.savez(f'{W15}/build/{DST}_fit_prelobe.npz', **st)
st['Vb'] = (V + D).astype(st['Vb'].dtype); np.savez(f'{W15}/build/{DST}_fit.npz', **st); print('EXLOBE wrote', DST)
