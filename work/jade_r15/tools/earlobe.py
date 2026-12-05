# earlobe.py TAG [k=v] : r20 skin agent. Textbook ear lobe: the fitted lobe ends in a pointed wedge with a flat cut; the drawings show a round, soft lobe.
# In the ear's own plane (u = towards the back of the head, v = up; depth along the ear normal untouched) the lower `zone` share of the ear is rescaled radially about
# the centre of the lobe's top line so that its outline becomes a superellipse arc (half-width a = the ear's half-width at that line, depth b = the lobe's own depth x
# `drop`). Vertices on the ear root (next to non-ear skin) stay; the weight grows over `rings` vertex rings into the ear. The ear POSITION does not change (canon).
# Edits Vb in build/TAG_fit.npz (backup TAG_fit_prelobe.npz; re-runs start from it). Run after earsculpt.py (prep19), before the build.
#   zone=0.30 drop=1.0 n=2.4 (superellipse exponent: 2 = ellipse) rings=3 smin=0.80 smax=1.40 k=1.0 (strength)
import sys, os, shutil; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
import numpy as np, geoclean
from r15lib import load
W15 = '/home/jade/Documents/vibesong/work/jade_r15'; TAG = sys.argv[1]; A_ = dict(a.split('=') for a in sys.argv[2:] if '=' in a); fa = lambda k, d: float(A_.get(k, os.environ.get('LOBE_' + k.upper(), d)))
fp = f'{W15}/build/{TAG}_fit.npz'; bk = f'{W15}/build/{TAG}_fit_prelobe.npz'
if not os.path.exists(bk): shutil.copy(fp, bk)
st = dict(np.load(bk)); b = load(f'{W15}/build/r13d_base.npz')['Body']; V0, tri, A, N0, skin_t = geoclean.topo(); ear_all = b['w_ears'] > 0.5; used = np.abs(N0).sum(1) > 0
V = st['Vb'].astype(np.float64).copy(); deg = np.maximum(np.asarray(A.sum(1)).ravel(), 1)
def sstep(a, b_, x): t = np.clip((x - a) / (b_ - a), 0, 1); return t * t * (3 - 2 * t)
for sx in (1, -1):
    e = ear_all & (V0[:, 0] * sx > 0) & used; P = V[e]; c = P.mean(0); w_, U = np.linalg.eigh(np.cov((P - c).T)); n = U[:, 0] * np.sign(U[0, 0] * sx)
    av = np.array([0, 1.0, 0]); av = av - (av @ n) * n; av /= np.linalg.norm(av); au = np.cross(av, n); au *= -np.sign(au[2])
    u = (V - c) @ au; v = (V - c) @ av; vmin = v[e].min(); h = v[e].max() - vmin; vt = vmin + fa('zone', 0.30) * h
    # root: ear vertices that touch non-ear skin; ring distance into the ear
    root = e & (np.asarray(A @ (~ear_all & used).astype(float)).ravel() > 0); d = np.where(root, 0, 99); cur = root.copy()
    for r in range(1, 12):
        nxt = e & (np.asarray(A @ cur.astype(float)).ravel() > 0) & (d == 99); d[nxt] = r; cur = cur | nxt
    lobe = e & (v < vt + 0.08 * h); top = e & (np.abs(v - vt) < 0.05 * h); uc = 0.5 * (u[top].min() + u[top].max()); a = 0.5 * (u[top].max() - u[top].min()); bdep = (vt - vmin) * fa('drop', 1.0)
    du = u - uc; dv = v - vt; th = np.arctan2(-dv, du); r_ = np.sqrt(du ** 2 + dv ** 2) + 1e-9   # th in (0, pi) = below the top line; 0 = back, pi = front
    # current outline radius per angle (max over lobe vertices in soft angular bins)
    bins = np.linspace(0, np.pi, 25); rcur = np.zeros(len(bins))
    for i, t0 in enumerate(bins):
        m = lobe & (dv < 0) & (np.abs(th - t0) < 0.20); rcur[i] = r_[m].max() if m.any() else np.nan
    ok = ~np.isnan(rcur); rcur = np.interp(bins, bins[ok], rcur[ok]); rcur = np.convolve(np.pad(rcur, 1, mode='edge'), [0.25, 0.5, 0.25], mode='valid')
    nn_ = fa('n', 2.4); rt = 1.0 / ((np.abs(np.cos(bins)) / a) ** nn_ + (np.abs(np.sin(bins)) / bdep) ** nn_) ** (1 / nn_)
    sc = np.clip(np.interp(np.clip(th, 0, np.pi), bins, rt / rcur), fa('smin', 0.80), fa('smax', 1.40))
    wgt = sstep(vt + 0.04 * h, vt - 0.10 * h, v) * sstep(0, fa('rings', 3), d.astype(float)) * e * fa('k', 1.0) * sstep(0.15, 0.6, r_ / np.maximum(np.interp(np.clip(th, 0, np.pi), bins, rcur), 1e-6))   # the outline moves, the middle of the lobe hardly
    s_ = 1 + wgt * (sc - 1); newu = uc + du * s_; newv = vt + dv * s_; Vn = V + np.outer(newu - u, au) + np.outer(newv - v, av)
    for _ in range(2):   # one light fairing of the moved lobe so the rescale leaves no step at the zone border
        m = (wgt > 0.02); avg = (A @ Vn) / deg[:, None]; dlt = (avg - Vn); dlt -= np.outer(dlt @ n, n); Vn[m] += 0.3 * dlt[m] * wgt[m][:, None]
    mv = np.linalg.norm(Vn - V, axis=1) * 1000
    print('EARLOBE', TAG, 'L' if sx > 0 else 'R', 'lobe verts', int((wgt > 0.02).sum()), 'half-width a %.1f mm depth b %.1f mm' % (a * 1000, bdep * 1000), 'outline scale min %.2f max %.2f' % (np.nanmin((rt / rcur)), np.nanmax(rt / rcur)), 'moved mm p50 %.2f max %.2f' % (np.median(mv[wgt > 0.02]), mv.max()), 'lowest point dy mm %.2f' % ((Vn[e][:, 1].min() - V[e][:, 1].min()) * 1000), flush=True)
    V = Vn
st['Vb'] = V.astype(st['Vb'].dtype); np.savez(fp, **st); print('EARLOBE', TAG, 'done', flush=True)
