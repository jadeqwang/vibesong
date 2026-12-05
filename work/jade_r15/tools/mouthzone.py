# mouthzone.py TAG : r20 mouth. Picks, on the base topology (r13d_base) with the fitted positions of build/TAG_fit.npz, the triangle sets fitlib.new_uvs uses when MOUTH20=1:
#   muzzle   = ONE uv island: r19 nose-base zone + philtrum column + cupid's bow + every outer-skin triangle of the nose/upper-lip area whose spherical uv overlaps another
#              outer triangle (fold triangles at the alar crease and the lip peak), + rings, whole quads, holes filled
#   interior = skin-class triangles of the mouth interior (back wall / floor behind the lips): they had spherical FACE uvs and showed chin/lip texels through the lip
#              parting (white dash) and in open mouths (tan interior) -> 'inner' swatch
# -> build/mouth20_zone.npz (static per character; topology never changes). Debug print + log/mouthzone_TAG.jpg (front view: muzzle green, overlap red)
import sys, os; os.environ.pop('MOUTH20', None); os.environ['NOSEUV'] = '1'; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components
TAG = sys.argv[1]; Aa = dict(a.split('=') for a in sys.argv[2:] if '=' in a); st = np.load(f'{W15}/build/{TAG}_fit.npz'); S = Scene(f'{W15}/build/r13d_base.npz'); b = S.D['Body']; Vb = st['Vb']; tri = b['tri']; nT = len(tri); n = len(Vb); mats = list(b['mats']); tm = b['tri_mat']
os.environ.pop('NOSEUV'); uv0 = new_uvs(S.D)[0].reshape(nT, 3, 2)   # plain spherical layout (no islands): where do outer triangles overlap?
skin = np.isin(tm, [mats.index('MH_Skin'), mats.index('MH_Face')]); cen = Vb[tri].mean(1)
inbox = skin & (np.abs(cen[:, 0]) < 0.04) & (cen[:, 1] > 1.37) & (cen[:, 1] < 1.44) & (cen[:, 2] < 0.08) & (cen[:, 2] > -0.03)
# topological: flood from the skin triangles that touch the mouth bag, through skin triangles inside the box only (the jaw underside is also in the box, but connects to the
# interior only through the lips and chin, z > .08: a plain box test put the dark swatch on the jaw line)
Tb = tri[tm == mats.index('MH_Inner')]; Gb = sp.coo_matrix((np.ones(2 * len(Tb)), (np.r_[Tb[:, 0], Tb[:, 1]], np.r_[Tb[:, 1], Tb[:, 2]])), shape=(n, n)); _, labb = connected_components(Gb, directed=False); bagv = np.zeros(n, bool)
for l in np.unique(labb[Tb[:, 0]]):
    t_ = Tb[labb[Tb[:, 0]] == l]
    if len(t_) >= 100: bagv[np.unique(t_)] = True
interior = inbox & bagv[tri].any(1)
for _ in range(60):
    iv = np.zeros(n, bool); iv[tri[interior]] = True; new_ = inbox & iv[tri].any(1) & ~interior
    if not new_.any(): break
    interior |= new_
print('MOUTHZONE interior: in box', int(inbox.sum()), 'flooded', int(interior.sum()))
outer = skin & ~interior; box = outer & (np.abs(cen[:, 0]) < 0.034) & (cen[:, 1] > 1.405) & (cen[:, 1] < 1.458) & (cen[:, 2] > 0.07)
R = 4096; u0, v0 = uv0[box].reshape(-1, 2).min(0) - 0.005; cnt = np.zeros((int(0.2 * R), int(0.2 * R)), np.int16); bi = np.nonzero(box)[0]; polys = {}
for i in bi:
    p = uv0[i]; c = p.mean(0); p = c + (p - c) * 0.92; q = np.stack([(p[:, 0] - u0) * R, (p[:, 1] - v0) * R], 1).astype(np.int32); polys[i] = q
    m = np.zeros_like(cnt, np.uint8); cv2.fillConvexPoly(m, q, 1); cnt += m
zr = nose_zone_tris(b); bi = np.array([i for i in bi if not zr[i]]); cnt[:] = 0
for i in bi: m = np.zeros_like(cnt, np.uint8); cv2.fillConvexPoly(m, polys[i], 1); cnt += m
ov = np.zeros(nT, bool)
for i in bi:
    m = np.zeros_like(cnt, np.uint8); cv2.fillConvexPoly(m, polys[i], 1); a = m.sum(); ov[i] = a > 0 and (cnt[m > 0] > 1).mean() > 0.15
col = box & (np.abs(cen[:, 0]) < 0.013) & (cen[:, 1] > float(dict(a.split('=') for a in sys.argv[2:] if '=' in a).get('ylo', 1.4125))) & (cen[:, 1] < 1.447) & (cen[:, 2] > 0.09)
seed = zr | col | ((ov & (cen[:, 1] > 1.409)) if 'ov' in sys.argv else False)
zv = np.zeros(n, bool); zv[tri[seed]] = True
A = sp.coo_matrix((np.ones(3 * nT), (np.r_[tri[:, 0], tri[:, 1], tri[:, 2]], np.r_[tri[:, 1], tri[:, 2], tri[:, 0]])), shape=(n, n)).tocsr(); A = A + A.T
ring = (A @ zv.astype(np.float64) > 0) | zv; z = outer & box & ring[tri].any(1) & ~(seed) ; muz = seed | (outer & box & zv[tri].sum(1) >= 2)   # one ring of triangles sharing an edge with the seed
for _ in range(3):   # fill holes: outer triangles all of whose vertices are zone vertices
    zv[:] = False; zv[tri[muz]] = True; muz |= outer & zv[tri].all(1) & (np.abs(cen[:, 0]) < 0.04) & (cen[:, 1] > 1.40) & (cen[:, 1] < 1.46) & (cen[:, 2] > 0.07)
def overlaps(sel_):   # triangles of sel_ whose (shrunk) spherical uv shares >15 % of its texels with another triangle of sel_
    c_ = np.zeros_like(cnt); ii_ = np.nonzero(sel_)[0]; o_ = np.zeros(nT, bool)
    for i in ii_: m = np.zeros_like(cnt, np.uint8); cv2.fillConvexPoly(m, polys[i], 1); c_ += m
    for i in ii_: m = np.zeros_like(cnt, np.uint8); cv2.fillConvexPoly(m, polys[i], 1); o_[i] = m.any() and (c_[m > 0] > 1).mean() > 0.15
    return o_
if 'grow' in sys.argv:   # r20: the island grows over every connected outer triangle that still overlaps in the spherical layout (alar-crease / nasolabial fold strips next to
    # the island kept pale fold texels = a tone step beside the mouth), inside the muzzle window only
    win = box & (np.abs(cen[:, 0]) < float(Aa.get('gx', 0.032))) & (cen[:, 1] > float(Aa.get('gy0', 1.416))) & (cen[:, 1] < float(Aa.get('gy1', 1.452)))
    for it in range(12):
        o_ = overlaps(box & ~muz); zv[:] = False; zv[tri[muz]] = True; add = o_ & win & zv[tri].any(1) & ~muz
        if not add.any(): break
        muz |= add
    for _ in range(3): zv[:] = False; zv[tri[muz]] = True; muz |= outer & box & zv[tri].all(1)
    print('MOUTHZONE grow: iterations', it, 'muzzle tris', int(muz.sum()), 'overlapping tris left in window', int((overlaps(box & ~muz) & win).sum()))
muz = quad_expand(b, muz) & outer
if 'smooth' in sys.argv:   # smooth border (tried in p6: island 729 tris reaches the cheeks, front lpips cost; OFF): Tutte puts the border on a circle, so a spike triangle (two border edges) becomes a zero-area sliver in uv (pale wedges). Fill the notches
    # between spikes (triangles with >= 2 zone vertices, twice), whole quads, then prune the remaining ears.
    wide = outer & (np.abs(cen[:, 0]) < 0.045) & (cen[:, 1] > 1.405) & (cen[:, 1] < 1.462) & (cen[:, 2] > 0.06)
    for _ in range(2): zv[:] = False; zv[tri[muz]] = True; muz |= wide & (zv[tri].sum(1) >= 2)
    muz = quad_expand(b, muz) & outer
    for _ in range(20):
        ec = {}; zi_ = np.nonzero(muz)[0]
        for k, t3 in zip(zi_, tri[zi_]):
            for a_, b_ in ((t3[0], t3[1]), (t3[1], t3[2]), (t3[2], t3[0])): ec.setdefault((min(a_, b_), max(a_, b_)), []).append(k)
        nb_ = np.zeros(nT, int)
        for v_ in ec.values():
            if len(v_) == 1: nb_[v_[0]] += 1
        ear = muz & (nb_ >= 2) & ~zr
        if not ear.any(): break
        muz &= ~ear
    print('MOUTHZONE border smoothed: muzzle tris', int(muz.sum()), 'overlapping tris left in window', int((overlaps(box & ~muz) & win).sum()))
# biggest edge-connected component only
em = {}; zi = np.nonzero(muz)[0]
for k, t3 in zip(zi, tri[zi]):
    for a_, b_ in ((t3[0], t3[1]), (t3[1], t3[2]), (t3[2], t3[0])): em.setdefault((min(a_, b_), max(a_, b_)), []).append(k)
pr = np.array([(v[0], v[1]) for v in em.values() if len(v) == 2]); _, l2 = connected_components(sp.coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), shape=(nT, nT)), directed=False)
cb = np.bincount(l2[zi]); keep = l2[zi] == np.argmax(cb); print('MOUTHZONE components', sorted(cb[cb > 0].tolist())[::-1][:6]); muz[zi[~keep]] = False
nbe = sum(1 for k, v in em.items() if len(v) == 1 and muz[v[0]]); nonman = sum(1 for v in em.values() if len(v) > 2)
print('MOUTHZONE', TAG, 'muzzle tris', int(muz.sum()), '(r19 zone', int(zr.sum()), ') overlap tris in box', int(ov.sum()), 'interior tris', int(interior.sum()), 'boundary edges', nbe, 'non-manifold', nonman, 'r19 zone lost', int((zr & ~muz).sum()))
# camo: lip-contact-ring triangles (lip swatch = dark red) that the fit dragged far below the parting onto / under the lower lip: one showed through a crack in 3/4 as a
# dark red tick under the lip. They take the spherical uv of the nearest true outer vertex instead (local lip / skin colour).
from mouthlib import lip_gap; from scipy.spatial import cKDTree as _KD
ll = lip_line_tris(b); _, glo, _ = lip_gap(Vb, tri, skin & ~interior); yg = float(np.nanmedian(glo)) if np.isfinite(glo).any() else 1.4093
camo = ll & ~muz & (cen[:, 1] < yg - float(Aa.get('camo', 0.004))) & (cen[:, 2] > 0.08); tov = np.zeros(n, bool); tov[tri[outer & ~ll]] = True; oi = np.nonzero(tov)[0]
csrc = oi[_KD(Vb[oi]).query(Vb[tri[camo]].reshape(-1, 3))[1]].reshape(-1, 3); print('MOUTHZONE camo tris', int(camo.sum()), 'parting y', round(yg, 4))
np.savez(f'{W15}/build/mouth20_zone.npz', muzzle=muz, interior=interior, overlap=ov, camo=camo, camo_src=csrc)
# debug: front orthographic picture
P = Vb[tri]; im = np.full((900, 900, 3), 40, np.uint8); o = np.argsort(cen[:, 2]); sc = 900 / 0.075
for i in o:
    if not (outer[i] and abs(cen[i, 0]) < 0.04 and 1.39 < cen[i, 1] < 1.465 and cen[i, 2] > 0.06): continue
    q = np.stack([(P[i][:, 0] + 0.0375) * sc, (1.465 - P[i][:, 1]) * sc], 1).astype(np.int32); c_ = (60, 200, 60) if muz[i] else (150, 150, 150)
    if ov[i]: c_ = (60, 60, 230) if muz[i] else (0, 200, 255)
    cv2.fillConvexPoly(im, q, c_); cv2.polylines(im, [q], True, (20, 20, 20), 1)
cv2.imwrite(f'{W15}/log/mouthzone_{TAG}.jpg', im)
