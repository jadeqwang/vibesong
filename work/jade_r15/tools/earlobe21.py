# earlobe21.py TAG [k=v] : r21 skin. Round, hanging ear lobe, designed in the FRONT view (the canon view for the ear, Jade's ruling: ear position = front drawing).
# Finding: seen from the front the fitted lobe is a wedge: its lowest point IS the attachment to the cheek (ear root), the outer outline runs straight down to it.
# The drawn lobe is a round U that hangs free and comes back up ~5 mm to join the cheek. r20's earlobe.py kept the root fixed, so it could not make that.
# Here, in the plane (X = |x| outwards, y up; depth z untouched): below the lobe's top line (lowest `zone` share of the ear) the outline is rescaled radially about the
# top-line centre onto a superellipse (half-width a = half the ear's width on the top line, depth b = the lobe's present depth x drop). The inner-lower corner (the old
# tip) rises, the middle drops, the ROOT MOVES TOO; the cheek skin next to it follows over `rings` vertex rings (diffused). Ear position / size above the top line unchanged.
# Edits Vb in build/TAG_fit.npz (backup TAG_fit_prelobe21.npz; re-runs start from it). Run after prep19 (earsculpt). Debug: tmp/r21_skin/lobe_TAG.png
#   zone=0.30 drop=1.0 n=2.2 smin=0.45 smax=1.6 k=1.0 rings=3 inset=0.15 (centre shift outwards, share of a)
import sys, os, shutil; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
import numpy as np, geoclean
from r15lib import load
W15 = '/home/jade/Documents/vibesong/work/jade_r15'; TAG = sys.argv[1]; A_ = dict(a.split('=') for a in sys.argv[2:] if '=' in a); fa = lambda k, d: float(A_.get(k, os.environ.get('S21_LOBE_' + k.upper(), d)))
fp = f'{W15}/build/{TAG}_fit.npz'; bk = f'{W15}/build/{TAG}_fit_prelobe21.npz'
if not os.path.exists(bk): shutil.copy(fp, bk)
st = dict(np.load(bk)); b = load(f'{W15}/build/r13d_base.npz')['Body']; V0, tri, A, N0, skin_t = geoclean.topo(); ear_all = b['w_ears'] > 0.5; used = np.zeros(len(V0), bool); used[tri[skin_t].ravel()] = True
V = st['Vb'].astype(np.float64).copy(); deg = np.maximum(np.asarray(A.sum(1)).ravel(), 1)
def sstep(a, b_, x): t = np.clip((x - a) / (b_ - a), 0, 1); return t * t * (3 - 2 * t)
D = np.zeros_like(V)
for sx in (1, -1):
    e = ear_all & (V0[:, 0] * sx > 0) & used; X = V[:, 0] * sx; Y = V[:, 1]; ymin = Y[e].min(); h = Y[e].max() - ymin; yt = ymin + fa('zone', 0.30) * h
    if fa('mode', 0) > 0:   # mode=1: plain rounding of the lobe tip. Laplacian fairing (it=12, lam=.5) of the lowest part of the ear AND the skin ring next to it; the sharp wedge
        # corner shrinks into a round end (a few mm shorter), nothing is rescaled, no flat cut (the superellipse rescale above made a boxy lobe: rejected).
        near = e.copy()
        for _ in range(int(fa('rings', 2))): near |= used & (np.asarray(A @ near.astype(float)).ravel() > 0)
        w = sstep(ymin + fa('z1', 0.26) * h, ymin + fa('z0', 0.10) * h, Y) * near * (Y > ymin - 0.012); Vs = V.copy()
        for _ in range(int(fa('it', 12))): Vs = Vs + fa('lam', 0.5) * w[:, None] * ((A @ Vs) / deg[:, None] - Vs)
        if fa('puff', 0.0) > 0:   # give back some volume along the ear-plane outward direction (keeps the lobe from looking thin)
            c_ = Vs[e & (w > 0.5)].mean(0); dd = Vs - c_; dd[:, 1] *= 0.3; Vs = Vs + fa('puff', 0.0) * w[:, None] * e[:, None] * dd / (np.linalg.norm(dd, axis=1, keepdims=True) + 1e-9) * 0.001
        if fa('keeplen', 1.0) > 0:   # the fairing shortens the lobe (3.5 mm: skin IoU in 3/4 fell under .97): stretch the lower ear back down to its old lowest point
            dy = Vs[e][:, 1].min() - ymin; wl = sstep(ymin + fa('z1', 0.26) * h * 1.6, ymin + 0.02 * h, Y) * near * (Y > ymin - 0.012); Vs[:, 1] -= fa('keeplen', 1.0) * dy * wl
        d = Vs - V; D += d; mv = np.linalg.norm(d, axis=1) * 1000
        print('EARLOBE21', TAG, 'L' if sx > 0 else 'R', 'mode 1: verts', int((w > 0.02).sum()), 'moved mm p50 %.2f max %.2f' % (np.median(mv[w > 0.02]), mv.max()), 'lowest point dy mm %.2f' % (((V + d)[e][:, 1].min() - ymin) * 1000), flush=True); continue
    top = e & (np.abs(Y - yt) < 0.05 * h); xin, xout = X[top].min(), X[top].max(); a = 0.5 * (xout - xin); xc = 0.5 * (xin + xout) + fa('inset', 0.15) * a; a = xout - xc; bdep = (yt - ymin) * fa('drop', 1.0)
    du = X - xc; dv = Y - yt; th = np.arctan2(-dv, du); r_ = np.sqrt(du ** 2 + dv ** 2) + 1e-9; lobe = e & (dv < 0.02 * h)   # th: 0 = outwards, pi/2 = down, pi = towards the head
    bins = np.linspace(0, np.pi, 25); rcur = np.full(len(bins), np.nan)
    for i, t0 in enumerate(bins):
        m = lobe & (dv < 0) & (np.abs(th - t0) < 0.20)
        if m.any(): rcur[i] = r_[m].max()
    ok = ~np.isnan(rcur); rcur = np.interp(bins, bins[ok], rcur[ok]); rcur = np.convolve(np.pad(rcur, 1, mode='edge'), [0.25, 0.5, 0.25], mode='valid')
    n_ = fa('n', 2.2); ain = xc - xin   # inner half-width (towards the head) is its own semi-axis
    aa = np.where(np.cos(bins) >= 0, a, ain); rt = 1.0 / ((np.abs(np.cos(bins)) / aa) ** n_ + (np.abs(np.sin(bins)) / bdep) ** n_) ** (1 / n_)
    sc = np.clip(np.interp(np.clip(th, 0, np.pi), bins, rt / rcur), fa('smin', 0.45), fa('smax', 1.6))
    frac = r_ / np.maximum(np.interp(np.clip(th, 0, np.pi), bins, rcur), 1e-6)
    wgt = sstep(0.01 * h, -0.08 * h, dv) * e * fa('k', 1.0) * sstep(0.10, 0.55, frac)
    s_ = 1 + wgt * (sc - 1); d = np.zeros_like(V); d[:, 0] = (du * s_ - du) * sx; d[:, 1] = dv * s_ - dv
    # the cheek / neck skin next to the ear follows: diffuse the ear displacement outwards over `rings` rings
    ring = np.where(e, 0, 99); cur = e.copy()
    for r in range(1, int(fa('rings', 3)) + 1):
        nxt = used & ~ear_all & (np.asarray(A @ cur.astype(float)).ravel() > 0) & (ring == 99); ring[nxt] = r; cur |= nxt
    fol = (ring > 0) & (ring < 99)
    for _ in range(40): d[fol] = ((A @ d) / deg[:, None])[fol]
    d[fol] *= sstep(fa('rings', 3) + 1, 0, ring[fol].astype(float))[:, None]
    for _ in range(3):   # light fairing of the moved lobe (in-plane only), so the rescale leaves no step
        Vn = V + d; avg = (A @ Vn) / deg[:, None]; dl = avg - Vn; dl[:, 2] = 0; m = (wgt > 0.05) & e; d[m] += 0.25 * dl[m] * wgt[m][:, None]
    D += d; mv = np.linalg.norm(d, axis=1) * 1000
    print('EARLOBE21', TAG, 'L' if sx > 0 else 'R', 'lobe verts', int((wgt > 0.02).sum()), 'a out/in %.1f/%.1f mm depth %.1f mm' % (a * 1000, ain * 1000, bdep * 1000), 'scale min %.2f max %.2f' % (np.nanmin(rt / rcur), np.nanmax(rt / rcur)), 'moved mm p50 %.2f max %.2f' % (np.median(mv[wgt > 0.02]), mv.max()), 'skin followers', int(fol.sum()), 'lowest point dy mm %.2f' % (((V + d)[e][:, 1].min() - ymin) * 1000), flush=True)
st['Vb'] = (V + D).astype(st['Vb'].dtype); np.savez(fp, **st); print('EARLOBE21', TAG, 'done', flush=True)
