"""lipseal.py TAG [f=0.85] [sigma=0.0025] : Opus interim (2026-12-05). The fitted neutral mouth is not closed: a slit between the lips shows
the inner lip surface and the TEETH (a white glint in the front view; judges' #1 tell "glossy lip seam"). Pulls the inner lip rim (lips-group
vertices shared by skin and mouth-bag triangles) towards the mouth mid-line by f (per 1 mm x-bin: mid = halfway between the upper and lower rim),
and carries the same offset to nearby lip / mouth-bag vertices with a Gaussian falloff (sigma m), so nothing tears.
Edits Vb in build/TAG_fit.npz (backup TAG_fit_preseal.npz). Run as PREFIT, before export_fit."""
import sys, shutil, numpy as np
sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tools')
from r15lib import W15
TAG = sys.argv[1]; o = dict(a.split('=', 1) for a in sys.argv[2:] if '=' in a); f = float(o.get('f', 0.85)); sig = float(o.get('sigma', 0.0025))
fp = f'{W15}/build/{TAG}_fit.npz'; shutil.copy(fp, f'{W15}/build/{TAG}_fit_preseal.npz'); st = dict(np.load(fp)); V = st['Vb'].astype(np.float64)
d = np.load(f'{W15}/build/r13d_base.npz', allow_pickle=True); tri = d['Body/tri']; mats = list(d['Body/mats']); tm = d['Body/tri_mat']; wl = d['Body/w_lips']
inner_t = tm == mats.index('MH_Inner'); skin_t = ~np.isin(tm, [mats.index('MH_Inner'), mats.index('MH_EyeBag')])
iv = np.zeros(len(V), bool); iv[tri[inner_t].reshape(-1)] = True; sv = np.zeros(len(V), bool); sv[tri[skin_t].reshape(-1)] = True
rim = np.nonzero(iv & sv & (wl > 0.3))[0]
print('rim verts', len(rim), 'x', V[rim, 0].min().round(4), V[rim, 0].max().round(4), 'y', V[rim, 1].min().round(4), V[rim, 1].max().round(4))
off = np.zeros((len(rim), 3)); x = V[rim, 0]; y = V[rim, 1]
for i in range(len(rim)):
    nb = np.abs(x - x[i]) < 0.0015
    if nb.sum() < 2: continue
    off[i, 1] = 0.5 * (y[nb].max() + y[nb].min())   # raw mid, smoothed below
ok = off[:, 1] != 0; pc = np.polyfit(x[ok], off[ok, 1], 4); off[:, 1] = (np.polyval(pc, x) - y) * f   # smooth mid-line (no wavy seam)
print('max rim move mm', round(float(np.abs(off).max() * 1000), 2), 'mean', round(float(np.abs(off[:, 1]).mean() * 1000), 2))
# propagate to lips-group and mouth-bag vertices near the rim
cand = np.nonzero(((wl > 0.05) | iv) & (np.linalg.norm(V - V[rim].mean(0), axis=1) < 0.05))[0]
D = np.linalg.norm(V[cand][:, None] - V[rim][None], axis=2); W = np.exp(-0.5 * (D / sig) ** 2); W[D > 3 * sig] = 0
num = W @ off; den = W.sum(1); dv = np.where(den[:, None] > 1e-6, num / np.maximum(den, 1e-6)[:, None], 0) * np.clip(den, 0, 1)[:, None]
V[cand] += dv; V[rim] = V[rim] - dv[np.searchsorted(cand, rim)] + off if np.all(np.isin(rim, cand)) else V[rim]
st['Vb'] = V.astype(st['Vb'].dtype); np.savez(fp, **st); print('lipseal', TAG, 'moved', int((np.abs(dv).sum(1) > 1e-5).sum()), 'verts')
