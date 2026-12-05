# mouthpoke.py TAG [gap=0.0025] : r20 mouth. Hidden mouth geometry (mouth bag, the skin-class interior ring behind the lips, gum ring) must stay BEHIND the outer skin:
# in j7 a ring triangle poked through the skin under the lower lip (dark red tick in 3/4) and a bag triangle through the mouth corner (shard). Every vertex that belongs to
# no outer-skin triangle and sits in front of (or < 1.5 mm behind) the outer skin along the nearest outer-skin normal is pushed back to gap behind it (lip-contact neighbourhood, w_lips >= lipw, left alone). Edits Vb in build/TAG_fit.npz (run after prep19).
import sys, os; os.environ['NOSEUV'] = '1'; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
TAG = sys.argv[1]; Aa = dict(a.split('=') for a in sys.argv[2:] if '=' in a); GAP = float(Aa.get('gap', 0.0025))
st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); S = Scene(f'{W15}/build/r13d_base.npz'); b = S.D['Body']; Vb = st['Vb'].copy(); tri = b['tri']; mats = list(b['mats']); tm = b['tri_mat']; n = len(Vb)
mz = np.load(os.environ.get('MZ20') or f'{W15}/build/mouth20_zone.npz'); skin = np.isin(tm, [mats.index('MH_Skin'), mats.index('MH_Face')]); outer = skin & ~mz['interior'] & ~lip_line_tris(b)
ov = np.zeros(n, bool); ov[tri[outer]] = True; cand = ~ov & (np.abs(Vb[:, 0]) < 0.05) & (Vb[:, 1] > 1.35) & (Vb[:, 1] < 1.45) & (Vb[:, 2] > 0.03); used = np.zeros(n, bool); used[tri] = True; cand &= used; ci = np.nonzero(cand)[0]
cen = Vb[tri].mean(1); fn = np.cross(Vb[tri[:, 1]] - Vb[tri[:, 0]], Vb[tri[:, 2]] - Vb[tri[:, 0]]); ot = np.nonzero(outer & (np.abs(cen[:, 0]) < 0.06) & (cen[:, 1] > 1.33) & (cen[:, 1] < 1.47) & (cen[:, 2] > 0.03) & (fn[:, 2] > 0))[0]
from scipy.spatial import cKDTree as _KD
vn = np.zeros((n, 3)); [np.add.at(vn, tri[ot][:, k], fn[ot]) for k in range(3)]; vn /= np.linalg.norm(vn, axis=1, keepdims=True) + 1e-12
T3 = Vb[tri[ot]]; bw = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [.5, .5, 0], [0, .5, .5], [.5, 0, .5], [1 / 3, 1 / 3, 1 / 3]]); SP = np.einsum('sk,tkc->tsc', bw, T3).reshape(-1, 3); SN = np.einsum('sk,tkc->tsc', bw, vn[tri[ot]]).reshape(-1, 3)
SN /= np.linalg.norm(SN, axis=1, keepdims=True) + 1e-12; SL = np.einsum('sk,tk->ts', bw, b['w_lips'][tri[ot]]).reshape(-1)
dist, j = _KD(SP).query(Vb[ci]); sd = ((Vb[ci] - SP[j]) * SN[j]).sum(1); LIPW = float(Aa.get('lipw', 2.0))
mv = (sd > -0.0015) & (dist < 0.004) & (SL[j] < LIPW) & bool(int(Aa.get('poke', 1))); dz = np.where(mv, -(sd + GAP), 0.0); Vb[ci] += dz[:, None] * SN[j]; hit = dist < 0.004
# SEAL: the closed lips left a slit up to 0.5 mm high over the middle 20 mm; the white TEETH showed through it (white dashes in the parting). Both lip rims move towards
# each other by half the slit + OVER each (falloff 3 mm away from the rim), until the front view shows no slit.
from mouthlib import lip_gap
OVER = float(Aa.get('over', 0.00015)); lm_ = skin & ~mz['interior']; lv = np.zeros(n, bool); lv[tri[lm_]] = True; lv &= (Vb[:, 2] > 0.085) & (np.abs(Vb[:, 0]) < 0.03); li = np.nonzero(lv)[0]; g0 = None
for it in range(6):
    xs, lo, hi = lip_gap(Vb, tri, lm_); ok = ~np.isnan(lo)
    if g0 is None: g0 = (int(ok.sum()), float((hi - lo)[ok].max() * 1000) if ok.any() else 0.0)
    if not ok.any(): break
    g = np.where(ok, hi - lo, 0.0); gd = np.convolve(np.maximum.reduce([np.roll(g, k_) for k_ in range(-6, 7)]), np.ones(9) / 9, 'same'); yl = np.interp(xs, xs[ok], lo[ok]); yh = np.interp(xs, xs[ok], hi[ok])
    gx = np.interp(Vb[li, 0], xs, gd); a = np.interp(Vb[li, 0], xs, yl); b2 = np.interp(Vb[li, 0], xs, yh); y = Vb[li, 1]
    def fall(d_): t_ = np.clip(1 - d_ / 0.003, 0, 1); return t_ * t_ * (3 - 2 * t_)
    low = y <= (a + b2) / 2; dy = np.where(low, fall(np.clip(a - y, 0, None)), -fall(np.clip(y - b2, 0, None))) * (gx / 2 + OVER) * (gx > 0); Vb[li, 1] += dy
xs, lo, hi = lip_gap(Vb, tri, lm_); ok = ~np.isnan(lo); print('MOUTHPOKE seal', TAG, 'slit columns / max mm before', g0, 'after', int(ok.sum()), float((hi - lo)[ok].max() * 1000) if ok.any() else 0.0, 'iterations', it, flush=True)
if not os.path.exists(f'{W15}/build/{TAG}_fit_prepoke.npz'): np.savez(f'{W15}/build/{TAG}_fit_prepoke.npz', **st)
st['Vb'] = Vb.astype(st['Vb'].dtype); np.savez(f'{W15}/build/{TAG}_fit.npz', **st)
print('MOUTHPOKE', TAG, 'candidates', len(ci), 'under skin line', int(hit.sum()), 'pushed back', int(mv.sum()), 'mm p50 max', (np.percentile(-dz[mv], 50) * 1000).round(2) if mv.any() else 0, (-dz.min() * 1000).round(2), 'y range of moved', Vb[ci][mv][:, 1].min().round(4) if mv.any() else '-', Vb[ci][mv][:, 1].max().round(4) if mv.any() else '-', flush=True)
