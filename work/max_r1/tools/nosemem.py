# nosemem.py TAG (r3 Max copy of Jade's sculpt19.py; only 'nose' (nostril membrane + pit) and 'lips' are used)
# sculpt19.py TAG [do=eyes,nose,jaw] : r19 hand sculpt on the fitted head (edits Vb / ec / es in build/TAG_fit.npz; first input kept once as TAG_fit_pre19.npz). Run after prep18.sh.
#  eyes: the fitted eyeball sat 5-10 mm BEHIND the lid rim (and still poked through at the outer corners): parallax clipped the iris in 3/4 views and the eye bag showed.
#        Now: each eyeball is a true sphere (fitlib sphere mode = negative es) placed by least squares 0.7 mm behind its lid rim and turning about its own centre;
#        the rim vertices are moved along the front view axis onto sphere + 0.7 mm (front outline unchanged), the lid skin follows (harmonic, 5 rings) and never dips
#        inside sphere + 0.7 mm; eye-bag vertices go inside the sphere (rim -> bag = the lid thickness).
import sys, os, shutil; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
import numpy as np
from scipy.optimize import least_squares
import geoclean
W15 = '/home/jade/Documents/vibesong/work/max_r1'
def edges(t): e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); e.sort(1); return set(map(tuple, e))
def rings(seed, A, allowed, k):
    """ring index (0 = seed) of vertices reached through 'allowed' vertices, -1 elsewhere"""
    r = np.where(seed, 0, -1); cur = seed.copy()
    for j in range(1, k + 1):
        nxt = (A @ cur.astype(np.float64) > 0) & allowed & (r < 0); r[nxt] = j; cur = nxt
    return r
def eyes(st, V0, tri, tm, A, R=0.0230, GAP=0.0012, CLR=0.0004):
    """sphere placed GAP behind the lid rim (robust least squares). The lids are NOT reshaped to the sphere (tried: creases, fins): only skin that would sit inside
    sphere + CLR is pushed forward along z, as a smooth bump (max of the needed push and its own neighbourhood average). Eye-bag vertices dive inside the sphere."""
    Vb = st['Vb'].astype(np.float64); d = np.load(f'{W15}/build/r13d_base.npz'); E = d['Eyes/V'].astype(np.float64); ec = st['ec'].astype(np.float64).copy(); es = st['es'].astype(np.float64).copy()
    skin_t = ~np.isin(tm, [2, 3]); skinv = np.zeros(len(V0), bool); skinv[np.unique(tri[skin_t])] = True; deg = np.asarray(A.sum(1)).ravel()
    for i, s in enumerate((1, -1)):
        bag = tri[tm == 3]; bag = bag[np.sign(V0[bag].mean(1)[:, 0]) == s]; rv = np.unique(np.array(sorted(edges(bag) & edges(tri[skin_t])))); rim = np.zeros(len(V0), bool); rim[rv] = True
        bagv = np.zeros(len(V0), bool); bagv[np.unique(bag)] = True; bagonly = bagv & ~rim; lid = skinv & ~bagonly
        P = Vb[rv]
        def f(x): r_ = np.linalg.norm(P - x, axis=1) - R - GAP; return np.where(r_ < 0, 3.0 * r_, r_)   # a poke costs three times a gap
        c = least_squares(f, ec[i] + [0, 0, -0.006], loss='soft_l1', f_scale=0.0015).x; res = (np.linalg.norm(P - c, axis=1) - R) * 1000
        m = E[:, 0] * s > 0; Pm = E[m]; x = np.linalg.lstsq(np.c_[2 * Pm, np.ones(len(Pm))], (Pm ** 2).sum(1), rcond=None)[0]; R0 = np.sqrt(x[3] + x[:3] @ x[:3])
        print('SCULPT eye', i, 'sphere centre moved mm', ((c - ec[i]) * 1000).round(1), 'R mm', R * 1000, 'rim clearance mm p10 %.2f p50 %.2f p90 %.2f min %.2f max %.2f' % (*np.percentile(res, [10, 50, 90]), res.min(), res.max()), flush=True)
        near = lid & (np.linalg.norm(Vb - c, axis=1) < R + 0.012); h2 = (R + CLR) ** 2 - (Vb[:, 0] - c[0]) ** 2 - (Vb[:, 1] - c[1]) ** 2
        need = np.where(near & (h2 > 0) & (Vb[:, 2] > c[2]), np.clip(c[2] + np.sqrt(np.clip(h2, 0, None)) - Vb[:, 2], 0, None), 0.0); dz = need.copy(); zone = rings(need > 0, A, lid, 6) >= 0
        for _ in range(12): dz = np.where(zone, np.maximum(need, 0.5 * dz + 0.5 * (A @ dz) / np.maximum(deg, 1)), 0.0)
        Vb[:, 2] += dz
        bi = np.nonzero(bagonly)[0]; dv = Vb[bi] - c; dn = np.linalg.norm(dv, axis=1); out = dn > R - 0.0015; Vb[bi[out]] = c + dv[out] / dn[out, None] * (R - 0.0015)
        print('SCULPT eye', i, 'skin verts that poked', int((need > 0).sum()), 'push mm max %.2f' % (need.max() * 1000), 'verts in the bump', int((dz > 1e-5).sum()), 'bag verts pulled in', int(out.sum()), flush=True)
        ec[i] = c; es[i] = -R / R0
    st['Vb'] = Vb.astype(np.float32); st['ec'] = ec.astype(np.float32); st['es'] = es.astype(np.float32)
def _inner_comps(V0, tri, tm):
    import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components
    T_ = tri[tm == 2]; n = len(V0); G = sp.coo_matrix((np.ones(2 * len(T_)), (np.r_[T_[:, 0], T_[:, 1]], np.r_[T_[:, 1], T_[:, 2]])), shape=(n, n)); _, lab = connected_components(G, directed=False)
    se = edges(tri[~np.isin(tm, [2, 3])]); out = []
    for l in np.unique(lab[T_[:, 0]]):
        t = T_[lab[T_[:, 0]] == l]; be = np.array(sorted(edges(t) & se)); bv = np.unique(be); out.append((t, bv, np.setdiff1d(np.unique(t), bv)))
    return out
def nose(st, V0, tri, tm, A, HUBW=5.0, RINGS=3):
    """nostril sills / columella rebuilt: each nostril opening (the two 28-triangle MH_Inner pockets) and the skin within RINGS rings below the wing line is replaced by a
    biharmonic membrane that also spans the opening through a hub vertex (weight HUBW), so the folded sills ('pillars') are gone and the hole shrinks to a small pit.
    The drawn nostril is then PAINTED on that surface (tools/nosepaint.py)."""
    import scipy.sparse as sp, scipy.sparse.linalg as spl
    Vb = st['Vb'].astype(np.float64); skin_t = ~np.isin(tm, [2, 3]); skinv = np.zeros(len(V0), bool); skinv[np.unique(tri[skin_t])] = True; n = len(V0)
    es_ = np.array(sorted(edges(tri[skin_t]))); As = sp.coo_matrix((np.ones(len(es_)), (es_[:, 0], es_[:, 1])), shape=(n, n)).tocsr(); As = As + As.T
    from fitlib import nostril_comps; comps = nostril_comps(V0, tri, tm); assert len(comps) == 2, len(comps)   # r3 Max: pockets joined to the mouth bag
    zone = np.zeros(n, bool); hubs = []
    for t, bv, iv in comps:
        rim = np.zeros(n, bool); rim[bv] = True; rg = rings(rim, As, skinv, RINGS); z = (rg >= 0) & (Vb[:, 1] < Vb[bv, 1].max() + 0.0015); zone |= z; hubs.append((bv, iv, Vb[bv].mean(0).copy()))
    # graph with one hub per nostril
    N2 = n + len(hubs); r_, c_, w_ = [es_[:, 0]], [es_[:, 1]], [np.ones(len(es_))]
    for k, (bv, iv, cen) in enumerate(hubs): r_.append(bv); c_.append(np.full(len(bv), n + k)); w_.append(np.full(len(bv), HUBW))
    Aw = sp.coo_matrix((np.concatenate(w_), (np.concatenate(r_), np.concatenate(c_))), shape=(N2, N2)).tocsr(); Aw = Aw + Aw.T
    L = sp.diags(np.asarray(Aw.sum(1)).ravel()) - Aw; M = L @ L; X = np.vstack([Vb, np.array([h[2] for h in hubs])]); zi = np.r_[np.nonzero(zone)[0], n + np.arange(len(hubs))]; zo = np.setdiff1d(np.arange(N2), zi)
    zo = zo[np.asarray(Aw[zo].sum(1)).ravel() > 0]   # only vertices of the skin graph
    Xn = X.copy(); Xn[zi] = np.asarray(spl.spsolve(M[zi][:, zi].tocsc(), -(M[zi][:, zo] @ X[zo]))).reshape(len(zi), 3); mv = np.linalg.norm(Xn[:n] - Vb, axis=1)
    for k, (bv, iv, cen) in enumerate(hubs):
        hub = Xn[n + k]; nrm_ = np.cross(Xn[bv[1]] - hub, Xn[bv[0]] - hub); 
        print('SCULPT nostril', k, 'opening bbox mm before', ((Vb[bv].max(0) - Vb[bv].min(0)) * 1000).round(1), 'after', ((Xn[bv].max(0) - Xn[bv].min(0)) * 1000).round(1), flush=True)
        Xn[iv] = hub + 0.2 * (Vb[iv] - cen) + np.array([0.0, 0.0015, -0.0015])   # the pocket: a small pit just up and behind the membrane
    Vb = Xn[:n]; print('SCULPT nose zone verts', int(zone.sum()), 'moved mm p50 %.2f max %.2f' % (np.median(mv[zone]) * 1000, mv.max() * 1000), flush=True); st['Vb'] = Vb.astype(np.float32)
def lips(st, V0, tri, tm, A, OVER=0.0003):
    """the lip parting: upper and lower lip edge brought together (they stood up to ~1 mm apart: teeth / background showed as a white line)"""
    Vb = st['Vb'].astype(np.float64); skin_t = ~np.isin(tm, [2, 3]); skinv = np.zeros(len(V0), bool); skinv[np.unique(tri[skin_t])] = True; n = len(V0)
    t, bv, iv = [c for c in _inner_comps(V0, tri, tm) if len(c[0]) >= 100][0]; bv = bv[(Vb[bv, 2] > 0.080) & (np.abs(Vb[bv, 0]) < 0.036) & (Vb[bv, 1] > 1.39) & (Vb[bv, 1] < 1.425)]
    es_ = np.array(sorted(edges(tri[skin_t]))); import scipy.sparse as sp; As = sp.coo_matrix((np.ones(len(es_)), (es_[:, 0], es_[:, 1])), shape=(n, n)).tocsr(); As = As + As.T
    nb_y = np.array([V0[As[v].indices][:, 1].mean() - V0[v, 1] for v in bv]); up = bv[nb_y > 0]; lo = bv[nb_y <= 0]; dy = np.zeros(n); gaps = []
    for u in up:
        j = lo[np.argsort(np.abs(Vb[lo, 0] - Vb[u, 0]))[:2]]; yl = Vb[j, 1].mean(); g = Vb[u, 1] - yl; gaps.append(g)
        if g > -OVER: dy[u] = -(g + OVER) / 2
    for l in lo:
        j = up[np.argsort(np.abs(Vb[up, 0] - Vb[l, 0]))[:2]]; yu = Vb[j, 1].mean(); g = yu - Vb[l, 1]
        if g > -OVER: dy[l] = (g + OVER) / 2
    rim = np.zeros(n, bool); rim[bv] = True; rg = rings(rim, As, skinv, 3); zone = rg > 0; dy = geoclean.harmonic(dy[:, None], zone, As)[:, 0]; Vb[:, 1] += dy * (rg >= 0)
    print('SCULPT lips rim verts upper', len(up), 'lower', len(lo), 'gap mm p50 %.2f max %.2f' % (np.median(gaps) * 1000, np.max(gaps) * 1000), 'moved max mm %.2f' % (np.abs(dy).max() * 1000), flush=True); st['Vb'] = Vb.astype(np.float32)
if __name__ == '__main__':   # r3 Max: GEO step (python tools/nosemem.py TAG), works on the CURRENT fit (no pre19 backup reload); NOSEDO env (default nose)
    TAG = sys.argv[1]; fp = f'{W15}/build/{TAG}_fit.npz'; st = dict(np.load(fp)); V0, tri, A, N, skin_t = geoclean.topo(); tm = np.load(f'{W15}/build/r13d_base.npz')['Body/tri_mat']
    for job in os.environ.get('NOSEDO', 'nose').split(','): globals()[job](st, V0, tri, tm, A)
    np.savez(fp, **st); print('NOSEMEM', TAG, 'done', flush=True)
