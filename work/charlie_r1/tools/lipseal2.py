"""lipseal2.py TAG [y0=1.402] [y1=1.426] [over=0.00015] [poke=1] [gap=0.0025] : Opus interim 2 (2026-12-05), Jade r20 mouth recipe (tools/mouthpoke.py
'seal' + poke, mouthzone 'interior' flood) adapted to Charlie. Unlike lipseal.py (rim -> mid-line, up to 2.3 mm, wavy seam, lips dE 2.9), this moves
both lip rims towards each other by only half the MEASURED slit (mouthlib.lip_gap: front orthographic scan for columns not covered by any front-facing
outer-skin triangle) + over, smoothstep falloff 3 mm from the rim, iterated until the slit is zero. Mouth-interior skin-class triangles are picked by
flooding from the mouth bag through a box (never a plain box: the jaw underside sits in it) and excluded from the outer skin.
poke=1: hidden mouth geometry (bag / interior ring) in front of or < 1.5 mm behind the outer skin is pushed gap behind it (corner shards).
Edits Vb in build/TAG_fit.npz (backup TAG_fit_preseal2.npz). Run as PREFIT (before export_fit). Writes build/TAG_mouthzone.npz (interior)."""
import sys, os, shutil, numpy as np
sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tools')
import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components; from scipy.spatial import cKDTree
from mouthlib import lip_gap
W = '/home/jade/Documents/vibesong/work/charlie_r1'
TAG = sys.argv[1]; A = dict(a.split('=', 1) for a in sys.argv[2:] if '=' in a)
Y0 = float(A.get('y0', 1.402)); Y1 = float(A.get('y1', 1.426)); OVER = float(A.get('over', 0.00015)); GAP = float(A.get('gap', 0.0025))
fp = f'{W}/build/{TAG}_fit.npz'; shutil.copy(fp, f'{W}/build/{TAG}_fit_preseal2.npz'); st = dict(np.load(fp)); Vb = st['Vb'].astype(np.float64)
d = np.load(f'{W}/build/r13d_base.npz', allow_pickle=True); tri = d['Body/tri']; mats = list(d['Body/mats']); tm = d['Body/tri_mat']; wl = d['Body/w_lips']; n = len(Vb); nT = len(tri)
skin = np.isin(tm, [mats.index('MH_Skin'), mats.index('MH_Face')]); cen = Vb[tri].mean(1)
# interior flood (mouthzone.py), box shifted to Charlie's mouth (lips y 1.411-1.420, z .097-.120)
inbox = skin & (np.abs(cen[:, 0]) < 0.04) & (cen[:, 1] > 1.38) & (cen[:, 1] < 1.45) & (cen[:, 2] < float(A.get('zin', 0.092))) & (cen[:, 2] > -0.03)
Tb = tri[tm == mats.index('MH_Inner')]; Gb = sp.coo_matrix((np.ones(2 * len(Tb)), (np.r_[Tb[:, 0], Tb[:, 1]], np.r_[Tb[:, 1], Tb[:, 2]])), shape=(n, n)); _, labb = connected_components(Gb, directed=False); bagv = np.zeros(n, bool)
for l in np.unique(labb[Tb[:, 0]]):
    t_ = Tb[labb[Tb[:, 0]] == l]
    if len(t_) >= 100: bagv[np.unique(t_)] = True
interior = inbox & bagv[tri].any(1)
for _ in range(60):
    iv = np.zeros(n, bool); iv[tri[interior]] = True; new_ = inbox & iv[tri].any(1) & ~interior
    if not new_.any(): break
    interior |= new_
print('interior: in box', int(inbox.sum()), 'flooded', int(interior.sum()), 'z range', cen[interior, 2].min().round(4) if interior.any() else '-', cen[interior, 2].max().round(4) if interior.any() else '-')
np.savez(f'{W}/build/{TAG}_mouthzone.npz', interior=interior)
outer = skin & ~interior
# POKE (mouthpoke.py): hidden verts behind the outer skin
fn = np.cross(Vb[tri[:, 1]] - Vb[tri[:, 0]], Vb[tri[:, 2]] - Vb[tri[:, 0]])
ov = np.zeros(n, bool); ov[tri[outer]] = True; used = np.zeros(n, bool); used[tri] = True
cand = ~ov & used & (np.abs(Vb[:, 0]) < 0.05) & (Vb[:, 1] > 1.36) & (Vb[:, 1] < 1.46) & (Vb[:, 2] > 0.03); ci = np.nonzero(cand)[0]
ot = np.nonzero(outer & (np.abs(cen[:, 0]) < 0.06) & (cen[:, 1] > 1.34) & (cen[:, 1] < 1.48) & (cen[:, 2] > 0.03) & (fn[:, 2] > 0))[0]
vn = np.zeros((n, 3)); [np.add.at(vn, tri[ot][:, k], fn[ot]) for k in range(3)]; vn /= np.linalg.norm(vn, axis=1, keepdims=True) + 1e-12
bw = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [.5, .5, 0], [0, .5, .5], [.5, 0, .5], [1 / 3, 1 / 3, 1 / 3]])
SP = np.einsum('sk,tkc->tsc', bw, Vb[tri[ot]]).reshape(-1, 3); SN = np.einsum('sk,tkc->tsc', bw, vn[tri[ot]]).reshape(-1, 3); SN /= np.linalg.norm(SN, axis=1, keepdims=True) + 1e-12
dist, j = cKDTree(SP).query(Vb[ci]); sd = ((Vb[ci] - SP[j]) * SN[j]).sum(1)
mv = (sd > -0.0015) & (dist < 0.004) & bool(int(A.get('poke', 1))); dz = np.where(mv, -(sd + GAP), 0.0); Vb[ci] += dz[:, None] * SN[j]
print('poke: candidates', len(ci), 'pushed back', int(mv.sum()), 'max mm', round(float(-dz.min() * 1000), 2) if mv.any() else 0)
# FOLD (opt-in fold=N): dark slivers beside the nose and dark mouth-corner shards in 3/4 are FOLDED triangles of the fitted mesh: their world normal points
# backwards (nz -.5..-.65; texels there are plain skin) and Godot shades them dark when seen edge-on from the side. Outer-skin triangles of the nasolabial /
# mouth-corner zone (fx0 < |x| < fx: the parting's inner-lip roll is hidden behind the sealed lips) with nz < fz (-0.2) and ny > -0.5 (not the nose underside): their verts get a uniform Laplacian step (0.5), re-picked each iteration, at most N iterations.
if int(A.get('fold', 0)):
    Au = sp.coo_matrix((np.ones(6 * nT), (np.r_[tri[:, 0], tri[:, 1], tri[:, 2], tri[:, 1], tri[:, 2], tri[:, 0]], np.r_[tri[:, 1], tri[:, 2], tri[:, 0], tri[:, 0], tri[:, 1], tri[:, 2]])), shape=(n, n)).tocsr(); Au.data[:] = 1; deg = np.asarray(Au.sum(1)).ravel()
    zone = outer & (np.abs(cen[:, 0]) < float(A.get('fx', 0.045))) & (np.abs(cen[:, 0]) > float(A.get('fx0', 0.016))) & (cen[:, 1] > 1.398) & (cen[:, 1] < float(A.get('fy1', 1.44))) & (cen[:, 2] > 0.075); V0 = Vb.copy(); FZ = float(A.get('fz', -0.2)); nb0 = None
    for it_ in range(int(A['fold'])):
        f_ = np.cross(Vb[tri[:, 1]] - Vb[tri[:, 0]], Vb[tri[:, 2]] - Vb[tri[:, 0]]); nz = f_[:, 2] / (np.linalg.norm(f_, axis=1) + 1e-12); ny = f_[:, 1] / (np.linalg.norm(f_, axis=1) + 1e-12); bad = zone & (nz < FZ) & (ny > -0.5)
        if nb0 is None: nb0 = int(bad.sum())
        if not bad.any(): break
        sv_ = np.zeros(n, bool); sv_[tri[bad]] = True; L_ = (Au @ Vb) / np.maximum(deg, 1)[:, None] - Vb; Vb[sv_] += 0.5 * L_[sv_]
    f_ = np.cross(Vb[tri[:, 1]] - Vb[tri[:, 0]], Vb[tri[:, 2]] - Vb[tri[:, 0]]); nz = f_[:, 2] / (np.linalg.norm(f_, axis=1) + 1e-12)
    ny = f_[:, 1] / (np.linalg.norm(f_, axis=1) + 1e-12); print('fold: backward tris', nb0, '->', int((zone & (nz < FZ) & (ny > -0.5)).sum()), 'iterations', it_ + 1, 'max move mm', round(float(np.abs(Vb - V0).max() * 1000), 2))
# SEAL
lv = np.zeros(n, bool); lv[tri[outer]] = True; lv &= (Vb[:, 2] > 0.09) & (np.abs(Vb[:, 0]) < 0.03); li = np.nonzero(lv)[0]; g0 = None
def fall(d_): t_ = np.clip(1 - d_ / 0.003, 0, 1); return t_ * t_ * (3 - 2 * t_)
for it in range(int(A.get('iters', 8))):
    xs, lo, hi = lip_gap(Vb, tri, outer, y0=Y0, y1=Y1); ok = ~np.isnan(lo)
    if g0 is None: g0 = (int(ok.sum()), round(float((hi - lo)[ok].max() * 1000), 3) if ok.any() else 0.0, round(float(np.nanmedian(hi - lo) * 1000), 3) if ok.any() else 0)
    if not ok.any(): break
    g = np.where(ok, hi - lo, 0.0); gd = np.convolve(np.maximum.reduce([np.roll(g, k_) for k_ in range(-6, 7)]), np.ones(9) / 9, 'same'); yl = np.interp(xs, xs[ok], lo[ok]); yh = np.interp(xs, xs[ok], hi[ok])
    gx = np.interp(Vb[li, 0], xs, gd); a = np.interp(Vb[li, 0], xs, yl); b2 = np.interp(Vb[li, 0], xs, yh); y = Vb[li, 1]
    low = y <= (a + b2) / 2; dy = np.where(low, fall(np.clip(a - y, 0, None)), -fall(np.clip(y - b2, 0, None))) * (gx / 2 + OVER) * (gx > 0); Vb[li, 1] += dy
xs, lo, hi = lip_gap(Vb, tri, outer, y0=Y0, y1=Y1); ok = ~np.isnan(lo)
print('seal', TAG, 'slit columns / max mm / median mm before', g0, 'after', int(ok.sum()), round(float((hi - lo)[ok].max() * 1000), 3) if ok.any() else 0.0, 'iterations', it, 'max vert move mm', round(float(np.abs(Vb - st['Vb']).max() * 1000), 2))
st['Vb'] = Vb.astype(st['Vb'].dtype); np.savez(fp, **st)
