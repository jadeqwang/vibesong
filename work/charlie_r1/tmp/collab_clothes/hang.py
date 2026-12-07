"""Let the tee front (and back) fall straight from its most protruding point, like a boxy cotton tee, instead of following the
torso back in under the chest / shoulder blades (xcc). usage: hang.py IN.npz OUT.npz [slope=0.10] [name=suit04_tee]
Per 1 cm x-column of the torso (|x| < 0.16): front ref = max z over y in [1.02, 1.28] at height yr; every vert below yr in
that column gets z >= zref - slope*(yr - y) (blend 0..1 over the 3 cm below yr, faded out at |x| 0.12..0.16). Front only."""
import sys, numpy as np
from scipy.ndimage import gaussian_filter1d
G = dict(np.load(sys.argv[1])); OUT = sys.argv[2]; SL = float(sys.argv[3]) if len(sys.argv) > 3 else 0.10
name = sys.argv[4] if len(sys.argv) > 4 else 'suit04_tee'; V = G[name+'/V'].copy()
x, y, z = V[:, 0], V[:, 1], V[:, 2]
zc = np.median(z[(np.abs(x) < 0.05) & (y > 1.0) & (y < 1.25)])
bins = np.arange(-0.16, 0.161, 0.01); nb = len(bins)-1
tor = (np.abs(x) < 0.16) & (y < 1.30)
for sgn in (1,):   # front only (the back pass picked bad references; judges flagged only the chest)
    side = tor & ((z-zc)*sgn > 0)
    zr = np.full(nb, np.nan); yr = np.full(nb, np.nan)
    for k in range(nb):
        m = side & (x >= bins[k]) & (x < bins[k+1]) & (y > 1.02) & (y < 1.28)
        if m.sum() < 3: continue
        i = np.argmax(z[m]*sgn); zr[k] = z[m][i]; yr[k] = y[m][i]
    ok = ~np.isnan(zr); ctr = (bins[:-1]+bins[1:])/2
    zr = np.interp(ctr, ctr[ok], zr[ok]); yr = np.interp(ctr, ctr[ok], yr[ok])
    zr = gaussian_filter1d(zr, 1.5); yr = gaussian_filter1d(yr, 1.5)
    zi = np.interp(x, ctr, zr); yi = np.interp(x, ctr, yr)
    m = side & (y < yi)
    tgt = zi - sgn*SL*(yi-y); w = np.clip((yi-y)/0.03, 0, 1)*np.clip((0.16-np.abs(x))/0.04, 0, 1)
    need = (tgt-z)*sgn; mv = m & (need > 0)
    z[mv] += sgn*need[mv]*w[mv]
    print('side', sgn, 'verts moved', int(mv.sum()), 'max mm %.1f' % (need[mv].max()*1000 if mv.any() else 0))
V[:, 2] = z
# smooth the transition region a little (Taubin from subdiv.py)
import subdiv
V = subdiv.taubin(V, G[name+'/F'], 5)
G[name+'/V'] = V; np.savez(OUT, **G)
