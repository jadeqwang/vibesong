# chin28.py TAG [k=3.0(mm) xs=14 xa=34 xb=50 y0=1.384 y1=1.400 z0=.045 z1=.070 dry out=FILE.npy mesh=final] : r25 chin fork (C28_CHIN). FORM fix, not an outline fit: the chin's horizontal
# sections are a trapezoid (flat front plate |x| < 6 mm, straight chamfers); round them by a smooth displacement along -Z ONLY: dz = -k (1 - exp(-(x/xs)^2)) * fades (above the labiomental
# fold y0..y1, behind z0..z1, lateral xa..xb). Front view (orthographic, looks along z) keeps every outline by construction; the profile outline is the midline (dz(0) = 0); only the 3/4 chin
# changes (far-side chin corner in, near side out). Edits Vb in build/TAG_fit.npz (backup TAG_fit_prechin28.npz; re-runs start from it): LAST prep line; expression keys are deltas and follow.
# mesh=final + out=FILE: apply the same field to build/TAG_base.npz Body/V and save (dry measuring with tmp/r28_chin/probe.py V=FILE).
import sys, os, shutil, numpy as np
W = '/home/jade/Documents/vibesong/work/jade_r15'; t = sys.argv[1]; Q = dict(k=3.0, xs=14.0, xa=34.0, xb=50.0, y0=1.384, y1=1.400, z0=0.045, z1=0.070, flat=0.0)
Q.update({a.split('=')[0]: float(a.split('=')[1]) for a in sys.argv[2:] if '=' in a and a.split('=')[0] in Q}); OUT = ([a[4:] for a in sys.argv if a.startswith('out=')] or [None])[0]
def sm(x, a, b): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
def field(V):
    x = np.abs(V[:, 0]) * 1e3; A = Q['k'] * 1e-3 * (1 - np.exp(-(x / Q['xs']) ** 2)) * (1 - sm(x, Q['xa'], Q['xb']))
    return -A * (1 - sm(V[:, 1], Q['y0'], Q['y1'])) * sm(V[:, 2], Q['z0'], Q['z1'])
if 'mesh=final' in sys.argv:
    V = np.load(f'{W}/build/{t}_base.npz', allow_pickle=True)['Body/V'].astype(np.float64); d = field(V); V[:, 2] += d; np.save(OUT, V); print(f'CHIN28 {t} final-mesh dry: moved {int((d < -2e-5).sum())} verts, max mm {-1e3 * d.min():.2f}'); sys.exit()
fp = f'{W}/build/{t}_fit.npz'; bk = f'{W}/build/{t}_fit_prechin28.npz'
if not os.path.exists(bk): shutil.copy(fp, bk)
st = dict(np.load(bk)); V = st['Vb'].astype(np.float64); d = field(V); V[:, 2] += d
print(f'CHIN28 {t} moved {int((d < -2e-5).sum())} verts along -z, max mm {-1e3 * d.min():.2f}, mean of moved {-1e3 * d[d < -2e-5].mean():.2f}; args {Q}', flush=True)
if 'dry' not in sys.argv: st['Vb'] = V.astype(st['Vb'].dtype); np.savez(fp, **st)
