# earhang22.py TAG [k=v] : r21 ear (wave two). Hanging lobe by a smooth front-plane field (X = |x| outwards, y up; depth untouched), after earlobe21 mode=1.
# Hand-read topology (tmp/r22_ear/lobe_topo_front.png, left ear): the lowest ear vertices ARE the root (7917 / 7928 / 7916 next to 7607 / 7615), the outline then climbs
# straight outwards = wedge. Field: dy = [ +up * exp(-((X - Xr) / wr)^2)  -  down * exp(-((X - Xr - off) / wd)^2) ] * fade(y): the junction with the cheek rises,
# the lobe belly (off mm outside the root) drops; applies to ear + 3 skin rings, mirrored by |x| per side (each side uses its own root: position preserved).
# Edits Vb in build/TAG_fit.npz (backup TAG_fit_prehang22.npz; re-runs start from it). k=v: up=3.0 down=1.5 wr=4.0 off=8.0 wd=5.0 y0=7 y1=18 (mm above the lobe bottom)
import sys, os, shutil; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
import numpy as np, geoclean
from r15lib import load
W15 = '/home/jade/Documents/vibesong/work/jade_r15'; TAG = sys.argv[1]; A_ = dict(a.split('=') for a in sys.argv[2:] if '=' in a); fa = lambda k, d: float(A_.get(k, d))
fp = f'{W15}/build/{TAG}_fit.npz'; bk = f'{W15}/build/{TAG}_fit_prehang22.npz'
if not os.path.exists(bk): shutil.copy(fp, bk)
st = dict(np.load(bk)); b = load(f'{W15}/build/r13d_base.npz')['Body']; V0, tri, A, N0, skin_t = geoclean.topo(); ear_all = b['w_ears'] > 0.5; used = np.zeros(len(V0), bool); used[tri[skin_t].ravel()] = True
V = st['Vb'].astype(np.float64).copy(); sstep = lambda a, b_, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b_ - a), 0, 1))
for sx in (1, -1):
    e = ear_all & (V0[:, 0] * sx > 0) & used; near = e.copy()
    for _ in range(3): near |= used & (np.asarray(A @ near.astype(float)).ravel() > 0)
    X = V[:, 0] * sx * 1000; Y = V[:, 1] * 1000; ymin = Y[e].min(); low = e & (Y < ymin + 1.5); Xr = X[low].min()     # root = inner end of the lobe bottom
    fade = 1 - sstep(ymin + fa('y0', 7), ymin + fa('y1', 18), Y); fade *= sstep(ymin - 14, ymin - 4, Y)
    dy = (fa('up', 3.0) * np.exp(-((X - Xr) / fa('wr', 4.0)) ** 2) - fa('down', 1.5) * np.exp(-((X - Xr - fa('off', 8.0)) / fa('wd', 5.0)) ** 2)) * fade * near
    dy = np.where(X < Xr, dy * np.exp(-((X - Xr) / (2 * fa('wr', 4.0))) ** 2) / np.maximum(np.exp(-((X - Xr) / fa('wr', 4.0)) ** 2), 1e-9), dy)   # cheek side: wider falloff
    V[:, 1] += dy / 1000; print('EARHANG22', TAG, 'L' if sx > 0 else 'R', 'root X mm %.1f verts moved %d dy mm min %.2f max %.2f | lobe bottom y %.4f -> %.4f' % (Xr, int((np.abs(dy) > 0.05).sum()), dy.min(), dy.max(), ymin / 1000, V[e, 1].min()), flush=True)
st['Vb'] = V.astype(st['Vb'].dtype); np.savez(fp, **st)
