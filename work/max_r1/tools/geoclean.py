# geoclean.py TAG [zones=jaw,...] : r18 geometry clean-up of fit crumple. In each zone the fit displacement (Vb - base) is replaced by its harmonic
# interpolation from the zone border (uniform graph Laplacian, Dirichlet border), so the clean base-mesh surface comes back, carried smoothly by the fit.
# Edits Vb in build/TAG_fit.npz (original kept once as TAG_fit_preclean.npz). Zones are picked on the BASE mesh (r13d_base), never on the crumpled fit.
import sys, os, shutil; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as spl
W15 = '/home/jade/Documents/vibesong/work/max_r1'
def topo(npz=f'{W15}/build/r13d_base.npz'):
    d = np.load(npz, allow_pickle=True); V0 = d['Body/V'].astype(np.float64); tri = d['Body/tri']; mats = list(d['Body/mats']); tm = d['Body/tri_mat']
    skin_t = ~np.isin(tm, [mats.index('MH_Inner'), mats.index('MH_EyeBag')])
    e = np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]); n = len(V0)
    A = sp.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)).tocsr(); A = ((A + A.T) > 0).astype(np.float64)
    fn = np.cross(V0[tri[:, 1]] - V0[tri[:, 0]], V0[tri[:, 2]] - V0[tri[:, 0]]); N = np.zeros_like(V0)
    for k in range(3): np.add.at(N, tri[skin_t][:, k], fn[skin_t])
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    return V0, tri, A, N, skin_t
def grow(m, A, k):
    for _ in range(k): m = m | (A @ m.astype(np.float64) > 0)
    return m
def harmonic(D, zone, A, power=1):
    """D (n,3) values; inside zone solve L^power x = 0 with the rest fixed"""
    L = sp.diags(np.asarray(A.sum(1)).ravel()) - A; M = L
    for _ in range(power - 1): M = M @ L
    i = np.nonzero(zone)[0]; o = np.nonzero(~zone)[0]; out = D.copy()
    out[i] = np.asarray(spl.spsolve(M[i][:, i].tocsc(), -(M[i][:, o] @ D[o]))).reshape(len(i), -1)
    return out
def zone_jaw(V0, N, A):   # underside of chin and jaw down to the top of the neck: faces down, never seen by the front / 3-4 drawings
    m = (N[:, 1] < -0.30) & (V0[:, 1] > 1.325) & (V0[:, 1] < 1.415) & (V0[:, 2] > -0.02) & (np.abs(V0[:, 0]) < 0.075)
    return grow(m, A, 1)
def zone_tongue(V0, N, A):   # the MakeHuman tongue (MH_Face material, inside the mouth): its root hangs below the chin underside and shows as shards between chin and neck
    return (np.abs(V0[:, 0]) < 0.026) & (V0[:, 1] > 1.350) & (V0[:, 1] < 1.400) & (V0[:, 2] > 0.018) & (V0[:, 2] < 0.082) & ((N[:, 1] > 0.05) | (N[:, 2] < -0.25))   # neck / underside skin there faces forward-down; the tongue faces up or back
def rim_verts(which):
    """skin vertices on the border of the hidden MH_Inner surfaces: 'nostril' (interiors above y 1.42, front of the face) or 'mouth' (the lip parting)"""
    d = np.load(f'{W15}/build/r13d_base.npz', allow_pickle=True); V0 = d['Body/V']; tri = d['Body/tri']; mats = list(d['Body/mats']); tm = d['Body/tri_mat']
    inner = tri[tm == mats.index('MH_Inner')]; c = V0[inner].mean(1); sel = inner[(c[:, 1] > 1.42) & (c[:, 2] > 0.07)] if which == 'nostril' else inner[c[:, 1] <= 1.42]
    skin = np.unique(tri[~np.isin(tm, [mats.index('MH_Inner'), mats.index('MH_EyeBag')])]); m = np.zeros(len(V0), bool); m[np.intersect1d(np.unique(sel), skin)] = True
    if which == 'nostril': m &= (V0[:, 2] > 0.085) & (np.abs(V0[:, 0]) < 0.03)
    return m
def zone_nosebase(V0, N, A):   # nostril rims, sills and the columella base: the fit folded them into pillars under the nostrils
    r = rim_verts('nostril'); z = grow(r, A, 3) & (np.abs(N).sum(1) > 0); return z & (V0[:, 1] < V0[r][:, 1].max() + 0.001)
def zone_undereye(V0, N, A):   # r2 (Max): the lower-lid crease band below each eye, where the fit left a fold that renders as a curved 'flake' under the eye
    import numpy as _np; st_ = dict(_np.load(f'{W15}/build/{TAG_}_fit.npz')); ec_ = st_['ec']; z = _np.zeros(len(V0), bool)
    for e in range(2): z |= (_np.abs(V0[:, 0] - ec_[e, 0]) < 0.020) & (V0[:, 1] < ec_[e, 1] - 0.007) & (V0[:, 1] > ec_[e, 1] - 0.024) & (V0[:, 2] > ec_[e, 2] - 0.012)
    return z & (_np.abs(N).sum(1) > 0)
ZONES = dict(jaw=zone_jaw, tongue=zone_tongue, nosebase=zone_nosebase, undereye=zone_undereye)
LIFT = dict(tongue=1.3830); SLOPE = 0.13   # jaw underside: metres of rise per metre towards the neck
  # after the relax, zone vertices below this height are pressed up to it (kept inside the head)
if __name__ == '__main__':
    TAG = TAG_ = sys.argv[1]; Aa = dict(a.split('=') for a in sys.argv[2:] if '=' in a); fp = f'{W15}/build/{TAG}_fit.npz'; bk = f'{W15}/build/{TAG}_fit_preclean.npz'
    if not os.path.exists(bk): shutil.copy(fp, bk)
    st = dict(np.load(bk)); V0, tri, A, N, skin_t = topo(); Vb = st['Vb'].astype(np.float64)
    for zn in Aa.get('zones', 'tongue,jaw').split(','):   # nosebase zone exists but is off (Jade r18: barely changes the folded sills)
        z = ZONES[zn](V0, N, A); D = Vb - V0; D2 = harmonic(D, z, A); mv = np.linalg.norm(D2 - D, axis=1)
        print('GEOCLEAN', zn, 'verts', int(z.sum()), 'moved mm p50 %.2f max %.2f' % (np.median(mv[z]) * 1000, mv.max() * 1000), flush=True); Vb = V0 + D2
        if zn == 'jaw':   # sculpt: the underside rises towards the neck (as in the profile drawings) so the front camera never sees it below the chin outline
            core = (N[:, 1] < -0.80) & z & (V0[:, 2] > 0.02); dy = np.zeros((len(V0), 1)); dy[core, 0] = SLOPE * np.clip(0.088 - V0[core, 2], 0, None)
            dy = harmonic(dy, z & ~core, A); Vb[:, 1] += dy[:, 0]; print('GEOCLEAN jaw underside raised up to %.1f mm' % (dy.max() * 1000))
        if zn in LIFT: lo = z & (Vb[:, 1] < LIFT[zn] + 0.004); Vb[lo, 1] = LIFT[zn] + 0.004 - (LIFT[zn] + 0.004 - Vb[lo, 1]) * 0.15; print('GEOCLEAN', zn, 'lifted', int(lo.sum()))
    st['Vb'] = Vb.astype(st['Vb'].dtype); np.savez(fp, **st)
