# geosmooth.py TAG : r2 smoothing of the fit displacement (Vb - base) over the front face skin: removes the fine horizontal ridges the fit left on the cheeks
# (they light up as stripes/specks in 3/4) while keeping the fitted shape. Eye and lip rims (and 2 rings) are held. GSITER / GSLAM env. Edits Vb in build/TAG_fit.npz.
import sys, os, numpy as np; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
import geoclean
W = '/home/jade/Documents/vibesong/work/max_r1'; TAG = sys.argv[1]; fp = f'{W}/build/{TAG}_fit.npz'; st = dict(np.load(fp))
V0, tri, A, N, skin_t = geoclean.topo(); Vb = st['Vb'].astype(np.float64); ec = st['ec']
d = np.load(f'{W}/build/r13d_base.npz', allow_pickle=True); mats = list(d['Body/mats']); tm = d['Body/tri_mat']; t_ = d['Body/tri']
inner = np.unique(t_[np.isin(tm, [mats.index('MH_Inner'), mats.index('MH_EyeBag')])]); sk = np.unique(t_[~np.isin(tm, [mats.index('MH_Inner'), mats.index('MH_EyeBag')])])
rim = np.zeros(len(V0), bool); rim[np.intersect1d(inner, sk)] = True; hold = geoclean.grow(rim, A, 2)
skm = np.zeros(len(V0), bool); skm[sk] = True
zone = skm & ~hold & (V0[:, 1] > 1.37) & (V0[:, 1] < 1.53) & (np.abs(V0[:, 0]) < 0.075) & (V0[:, 2] > 0.02)
deg = np.asarray(A.sum(1)).ravel(); D = Vb - V0; lam = float(os.environ.get('GSLAM', '0.4'))
for _ in range(int(os.environ.get('GSITER', '6'))):
    Lp = (A @ D) / np.maximum(deg, 1)[:, None] - D; D[zone] += lam * Lp[zone]
mv = np.linalg.norm(V0 + D - Vb, axis=1); print('GEOSMOOTH', TAG, 'zone verts', int(zone.sum()), 'moved mm p50 %.3f max %.2f' % (np.median(mv[zone]) * 1000, mv.max() * 1000))
st['Vb'] = (V0 + D).astype(st['Vb'].dtype); np.savez(fp, **st)
