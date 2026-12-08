# Dress the candidate glb: append shirt, jeans (MPFB male_casualsuit03, CC0) and shoes (punkduck tennis shoes, CC BY 3.0)
# as skinned meshes on the Body's skin; existing JSON entries and binary bytes are kept (garm/xmc_glbappend.py).
# Skin weights: each garment vertex takes the glb Body weights at its anchor point on the Body surface.
# usage: xmc_dress.py BODY.glb SUIT_FIT.npz SHOES.npz OUT.glb
import sys, numpy as np, trimesh
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/torso/tools'); sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/garm')
from xmc_glb import GLB
import xmc_glbappend as ga
D = '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes'
BODY, SUIT, SHOES, OUT = sys.argv[1:5]
g = GLB(BODY); pr = g.J['meshes'][0]['primitives'][0]
Pg = g.get(pr['attributes']['POSITION']).astype(float); G = np.stack([Pg[:, 0], -Pg[:, 2], Pg[:, 1]], 1)
GF = g.get(pr['indices']).reshape(-1, 3); GJ = g.get(pr['attributes']['JOINTS_0']).astype(int); GW = g.get(pr['attributes']['WEIGHTS_0']).astype(float)
if GW.max() > 1.5: GW /= 255.0 if GW.max() < 256 else 65535.0
NJ = GJ.max() + 1
gb = trimesh.Trimesh(G, GF, process=False)
def dense(vi):
    Wd = np.zeros((len(vi), NJ)); 
    for k in range(4): np.add.at(Wd, (np.arange(len(vi)), GJ[vi, k]), GW[vi, k])
    return Wd
def weights_at(tri, bc):
    Wd = sum(dense(GF[tri, c]) * bc[:, c:c + 1] for c in range(3))
    J = np.argsort(-Wd, 1)[:, :4]; W = np.take_along_axis(Wd, J, 1); W /= W.sum(1, keepdims=True); return J, W
def build(name, X, SF, SUV, J4, W4, mat, crease=None):
    # split vertices by (vertex, uv) corner, triangulate quads/ngons
    key = {}; V = []; UV = []; JJ = []; WW = []; F = []
    for f, u in zip(SF, SUV):
        ids = []
        for vi, uu in zip(f, u):
            k = (int(vi), round(float(uu[0]), 6), round(float(uu[1]), 6))
            if k not in key: key[k] = len(V); V.append(X[vi]); UV.append((uu[0], 1 - uu[1])); JJ.append(J4[vi]); WW.append(W4[vi])
            ids.append(key[k])
        for t in range(1, len(ids) - 1): F.append((ids[0], ids[t], ids[t + 1]))
    V = np.array(V); F = np.array(F)
    N = trimesh.Trimesh(V, F, process=False).vertex_normals
    if crease is not None:
        # hard edges (library shoe: sole edge, toe cap, eyelets read as one blob with fully smoothed normals): split every
        # corner whose face normal is > crease deg from the vertex's mean, normal = mean of the faces within the crease
        tm = trimesh.Trimesh(V, F, process=False); fn = tm.face_normals; cosc = np.cos(np.radians(crease))
        vf = [[] for _ in range(len(V))]
        for fi, f in enumerate(F):
            for c in range(3): vf[f[c]].append(fi)
        V2, N2, UV2, J2, W2 = list(V), [], list(UV), list(JJ), list(WW); F2 = F.copy(); N2 = [None] * len(V); key2 = {}
        for fi, f in enumerate(F):
            for c in range(3):
                v = f[c]; grp = [g_ for g_ in vf[v] if fn[g_] @ fn[fi] > cosc]; nn = fn[grp].sum(0); nn /= np.linalg.norm(nn) + 1e-12
                k = (v, tuple(np.round(nn, 2)))
                if k not in key2:
                    if N2[v] is None: key2[k] = v; N2[v] = nn
                    else:
                        key2[k] = len(V2); V2.append(V[v]); UV2.append(UV[v]); J2.append(JJ[v]); W2.append(WW[v]); N2.append(nn)
                F2[fi, c] = key2[k]
        V, F, UV, JJ, WW = np.array(V2), F2, UV2, J2, W2; N = np.array([n_ if n_ is not None else np.array([0, 0, 1.0]) for n_ in N2])
    gv = lambda A: np.stack([A[:, 0], A[:, 2], -A[:, 1]], 1)       # Blender -> glTF
    return dict(name=name, V=gv(V), N=gv(N), F=F, UV=np.array(UV), J=np.array(JJ), W=np.array(WW), material=mat)
S = np.load(SUIT, allow_pickle=True); X = S['X']; lab = S['lab']; SF = [list(map(int, f)) for f in S['SF']]; SUV = [np.array(u, float) for u in S['SUV']]
assert (S['gfaces'] == GF).all(), 'suit anchors were made on another body'
J4, W4 = weights_at(S['t_an'], S['bca'])
# final clearance (after the shirt fit moved vertices): smoothed outward push so no Body point is within CLEAR of the cloth
from scipy.sparse import csr_matrix
def clear_push(X, faces, CLEAR=0.005, its=5):
    e = np.array([(a, b) for f in faces for a, b in zip(f, f[1:] + f[:1])]); n = len(X)
    A = csr_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)); A = ((A + A.T) > 0).astype(float); deg = np.maximum(A.sum(1).A1, 1)[:, None]
    X = X.copy(); hist = []
    for it in range(its):
        cp, d, t = trimesh.proximity.closest_point(gb, X); sd = np.sign(((X - cp) * gb.face_normals[t]).sum(1)) * d
        need = np.where(sd > -0.012, np.clip(CLEAR - sd, 0, None), 0)   # deeper = mis-signed (crotch / armpit neighbours), leave
        hist.append((int((need > 0).sum()), round(float(need.max() * 1000), 1)))
        if need.max() < 5e-4: break
        Dv = need[:, None] * gb.face_normals[t]
        for k in range(3): Dv = np.where(need[:, None] > 0, Dv, 0.6 * (A @ Dv) / deg)
        if FROZEN is not None: Dv[FROZEN] = 0
        X += Dv
    return X, hist
# xmc109 clear_skip_collar=1: the real collar (xmc_collar_real) carries its own clearance; the Body face normals wind inward round
# the neck (xmn10T), so the push here dragged the left collar front 8-13 mm into a spike. Freeze the collar verts.
FROZEN = None
if dict(a.split('=', 1) for a in sys.argv[5:] if '=' in a).get('clear_skip_collar', '0') == '1' and 'collar_grid' in S.files:
    _cb, _nR, _K, _ = [int(v) for v in S['collar_grid']]; FROZEN = np.zeros(len(X), bool); FROZEN[_cb:_cb + _nR * _K] = True
    print('CLEAR frozen collar verts', int(FROZEN.sum()))
X, hist = clear_push(X, SF); print('CLEAR shirt+jeans (n, max mm) per iteration', hist)
# shirt worn OVER the jeans (untucked, as drawn): shirt verts below the waistband go radially outside the jeans + 4 mm
shirt_ = int(np.argmax([X[lab == c, 2].mean() for c in range(lab.max() + 1)]))
JF3 = np.array([(f[0], f[k], f[k + 1]) for f in SF if lab[f[0]] != shirt_ for k in range(1, len(f) - 1)])
jm_ = trimesh.Trimesh(X, JF3, process=False)
sv_ = np.flatnonzero((lab == shirt_) & (X[:, 2] < 1.04))
ybar = X[lab != shirt_][X[lab != shirt_][:, 2] > 0.85, 1].mean()
moved = 0
for it in range(3):
    cpj, dj, tj = trimesh.proximity.closest_point(jm_, X[sv_])
    rp = np.hypot(X[sv_, 0], X[sv_, 1] - ybar); rj = np.hypot(cpj[:, 0], cpj[:, 1] - ybar)
    need = (rj + 0.004 - rp) * (dj < 0.03)
    k_ = need > 0; moved = max(moved, int(k_.sum()))
    sc = (rp[k_] + need[k_]) / np.maximum(rp[k_], 1e-6)
    X[sv_[k_], 0] *= sc; X[sv_[k_], 1] = ybar + (X[sv_[k_], 1] - ybar) * sc
print('SHIRT over jeans: verts moved', moved)
# round 3c: the shirt hangs straight from its widest point (seat / hips) to the hem instead of following the jeans back
# in under the seat (read as a bulge): per vertex below HANG_Z, radius about the jeans axis = max radius of the shirt at the
# same angle (+-ang) anywhere between it and HANG_Z (a descending running max), then a light smoothing of the added offset.
KWh = dict(a.split('=', 1) for a in sys.argv[5:] if '=' in a)
if float(KWh.get('hang', 1)) > 0:
    HZ = float(KWh.get('hang_z', 1.02)); ANG = np.radians(float(KWh.get('hang_ang', 5)))
    sv = np.flatnonzero((lab == shirt_) & (X[:, 2] < HZ + 0.06))
    th = np.arctan2(X[sv, 1] - ybar, X[sv, 0]); rr = np.hypot(X[sv, 0], X[sv, 1] - ybar); zz = X[sv, 2]
    dth = np.abs((th[:, None] - th[None, :] + np.pi) % (2 * np.pi) - np.pi)
    ok = (dth < ANG) & (zz[None, :] >= zz[:, None]) & (zz[None, :] <= HZ)
    rmax = np.maximum(rr, np.where(ok, rr[None, :], 0).max(1))
    add_ = np.where(zz < HZ, rmax - rr, 0)
    nb = (dth < 2 * ANG) & (np.abs(zz[:, None] - zz[None, :]) < 0.03)
    add_ = np.maximum(add_, 0.5 * (nb * add_[None, :]).sum(1) / nb.sum(1))      # smooth, never below the running max
    sc = (rr + add_) / np.maximum(rr, 1e-6)
    X[sv, 0] *= sc; X[sv, 1] = ybar + (X[sv, 1] - ybar) * sc
    print('HANG shirt verts moved', int((add_ > 5e-4).sum()), 'max mm', round(float(add_.max() * 1000), 1))
# weights from the Body point under each FINAL cloth vertex (nearest triangle whose normal agrees with the cloth normal);
# the transfer anchors came from fit_body space and put shoulder-blade / armpit cloth on arm weights -> poke-through in A-pose
if 'wmode=anchor' not in sys.argv:
    from scipy.spatial import cKDTree
    T3 = np.array([(f[0], f[k], f[k + 1]) for f in SF for k in range(1, len(f) - 1)])
    cn = trimesh.Trimesh(X, T3, process=False).vertex_normals
    kd = cKDTree(gb.triangles_center); dd, ii = kd.query(X, k=24); tri = np.empty(len(X), int)
    for r in range(len(X)):
        ok = (gb.face_normals[ii[r]] @ cn[r]) > 0.3
        tri[r] = ii[r][np.argmax(ok)] if ok.any() else ii[r][0]
    cpw = trimesh.triangles.closest_point(gb.triangles[tri], X); bcw = np.clip(trimesh.triangles.points_to_barycentric(gb.triangles[tri], cpw), 0, 1)
    J4, W4 = weights_at(tri, bcw / bcw.sum(1, keepdims=True))
    if 'wsym=0' not in sys.argv:
        # round 3: one-triangle lookups gave lopsided shoulders (Max's left shoulder top 0.92 LeftArm vs right 0.69 RightArm ->
        # the left shirt shoulder dropped 2.6 cm more in the A-pose). Smooth the weights over the cloth graph, then average each
        # vertex with its x-mirror partner (Left<->Right joints swapped).
        Wd = np.zeros((len(X), NJ))
        for k in range(4): np.add.at(Wd, (np.arange(len(X)), J4[:, k]), W4[:, k])
        A = csr_matrix((np.ones(len(T3) * 6), (np.r_[T3[:, 0], T3[:, 1], T3[:, 2], T3[:, 1], T3[:, 2], T3[:, 0]],
                                                np.r_[T3[:, 1], T3[:, 2], T3[:, 0], T3[:, 0], T3[:, 1], T3[:, 2]])), shape=(len(X), len(X)))
        A.data[:] = 1.0; deg = np.asarray(A.sum(1)).ravel() + 1e-9
        for _ in range(3): Wd = 0.5 * Wd + 0.5 * (A @ Wd) / deg[:, None]
        jn = [g.J['nodes'][j]['name'] for j in g.J['skins'][0]['joints']]
        sw = lambda n: n.replace('Left', '#').replace('Right', 'Left').replace('#', 'Right')
        perm = np.array([jn.index(sw(n)) if sw(n) in jn else i for i, n in enumerate(jn)])[:NJ]
        dm, pm = cKDTree(X * np.array([-1.0, 1.0, 1.0])).query(X)
        ok = dm < 0.015
        Wm = Wd[pm][:, perm]
        Wd[ok] = 0.5 * (Wd[ok] + Wm[ok])
        # xmc91: sleeve slab weights - each forearm-side sleeve vertex (incl. the rolled cuff tube) takes the mean Body weights of the
        # arm slice at its arm-axis position, so the cuff ring follows the skin slice under it (xmg4: cuff opened at the bent elbow,
        # tube verts on the inner roll had picked torso / upper-arm triangles by normal agreement)
        _kw = dict(a.split('=', 1) for a in sys.argv[5:] if '=' in a); SLX = float(_kw.get('sleeve_slab_x', 0))
        if SLX > 0:
            shirt_ = int(np.argmax([X[lab == c, 2].mean() for c in range(lab.max() + 1)])); WG = dense(np.arange(len(G))); nsl = 0
            for v in np.flatnonzero((lab == shirt_) & (np.abs(X[:, 0]) > SLX)):
                m = (np.sign(G[:, 0]) == np.sign(X[v, 0])) & (np.abs(G[:, 0]) > SLX - 0.05) & (np.abs(G[:, 0] - X[v, 0]) < 0.008) & (np.abs(G[:, 2] - X[v, 2]) < 0.10) & (np.abs(G[:, 1] - X[v, 1]) < 0.10)
                if m.sum() >= 3: Wd[v] = WG[m].mean(0); nsl += 1
            print('SLEEVE_SLAB verts', nsl)
        J4 = np.argsort(-Wd, 1)[:, :4]; W4 = np.take_along_axis(Wd, J4, 1); W4 /= W4.sum(1, keepdims=True)
        print('WSYM mirrored', int(ok.sum()), 'of', len(X))
# xmc109 head2neck=1: no cloth vertex follows the Head joint (the collar band picked Head weights from the jaw/neck triangles by
# normal agreement -> spikes / teeth on the collar top whenever the head turns or tilts); Head weight is moved onto Neck.
if dict(a.split('=', 1) for a in sys.argv[5:] if '=' in a).get('head2neck', '0') == '1':
    _jn = [g.J['nodes'][j]['name'] for j in g.J['skins'][0]['joints']]; _ih, _in = _jn.index('Head'), _jn.index('Neck')
    _mh = J4 == _ih; _nh = int(_mh.any(1).sum()); J4 = J4.copy(); W4 = W4.copy()
    for r in np.flatnonzero(_mh.any(1)):
        wh = W4[r][J4[r] == _ih].sum(); W4[r][J4[r] == _ih] = 0
        if (J4[r] == _in).any(): W4[r][np.argmax(J4[r] == _in)] += wh
        else: k = int(np.argmax(J4[r] == _ih)); J4[r, k] = _in; W4[r, k] = wh
    print('HEAD2NECK cloth verts', _nh)
shirt = int(np.argmax([X[lab == c, 2].mean() for c in range(lab.max() + 1)]))
gar = []
for gid, nm in ((shirt, 'MaxShirt'), (1 - shirt, 'MaxJeans')):
    fs = [i for i, f in enumerate(SF) if lab[f[0]] == gid]
    gar.append(build(nm, X, [SF[i] for i in fs], [SUV[i] for i in fs], J4, W4, dict(tex=0, pbrMetallicRoughness=dict(metallicFactor=0.0, roughnessFactor=0.9), doubleSided=True)))
H = np.load(SHOES, allow_pickle=True); XS = H['X']; HF = [list(map(int, f)) for f in H['SF']]; HUV = [np.array(u, float) for u in H['SUV']]
cp, d, t = trimesh.proximity.closest_point(gb, XS); bc = trimesh.triangles.points_to_barycentric(gb.triangles[t], cp)
J5, W5 = weights_at(t, np.clip(bc, 0, 1) / np.clip(bc, 0, 1).sum(1, keepdims=True))
gar.append(build('MaxShoes', XS, HF, HUV, J5, W5, dict(tex=1, pbrMetallicRoughness=dict(metallicFactor=0.0, roughnessFactor=0.8), doubleSided=True), crease=float(dict(a.split('=', 1) for a in sys.argv[5:] if '=' in a).get('shoe_crease', 40)) or None))
ims = [('max_suit', open(f'{D}/garm/tex/xmc_suit_diffuse.png', 'rb').read()), ('max_shoes', open(dict(a.split('=', 1) for a in sys.argv[5:] if '=' in a).get('shoetex', f'{D}/garm/tex/xmc_shoes_diffuse.png'), 'rb').read())]   # shoetex= library shoe palette (xmc_libshoe.py)
# hide Body triangles fully covered by the cloth (standard game practice: no skin can poke through in any pose).
# Vertex count, UVs, weights, morphs untouched; only the index list of the Body primitive shrinks. Head/neck (z >= ZMAX)
# never hidden; a margin keeps skin near cuffs / collar / hem / shoe tops.
SRC = BODY
if 'hide=0' not in sys.argv:
    from scipy.spatial import cKDTree
    ZMAX = float(dict(a.split("=") for a in sys.argv[5:] if "=" in a).get("zmax", 1.36))
    import xmc_posed as xp
    jmap = np.array([xp.cs.bi.get(g.J['nodes'][j]['name'], -1) for j in g.J['skins'][0]['joints']])
    def dense_cs(J, W):
        Wd = np.zeros((len(J), len(xp.cs.names)))
        for k in range(4): np.add.at(Wd, (np.arange(len(J)), np.maximum(jmap[J[:, k]], 0)), W[:, k] * (jmap[J[:, k]] >= 0))
        return Wd / np.maximum(Wd.sum(1, keepdims=True), 1e-9)
    def covered(Bv, Xc, Fc, margin):
        T3 = np.array([(f[0], f[k], f[k + 1]) for f in Fc for k in range(1, len(f) - 1)])
        cm = trimesh.Trimesh(Xc, T3, process=False); bm = trimesh.Trimesh(Bv, GF, process=False)
        ed = np.sort(cm.edges, 1); u, c = np.unique(ed, axis=0, return_counts=True); bnd = np.unique(u[c == 1])
        if len(Xc) and Xc[:, 2].max() < 0.3:   # shoes (xmc80: 12k-face scan sneaker): query only points near them, far points would make every face a candidate
            near = Bv[:, 2] < Xc[:, 2].max() + 0.06; cp = Bv + 1.0; d = np.full(len(Bv), 1.0); t = np.zeros(len(Bv), int)
            cp[near], d[near], t[near] = trimesh.proximity.closest_point(cm, Bv[near])
        else: cp, d, t = trimesh.proximity.closest_point(cm, Bv)
        inside = (((cp - Bv) * bm.vertex_normals).sum(1) > -0.002) | (((cp - Bv) * cm.face_normals[t]).sum(1) > -0.002)
        db = cKDTree(Xc[bnd]).query(Bv)[0]
        thr = np.where((G[:, 2] > 1.25) & (G[:, 1] > -0.02) & (np.abs(G[:, 0]) < 0.15), min(margin, 0.015), margin)   # the neckline is covered by the collar (|x| < .15: in the T-proxy the forearms are at z 1.27 too -> holes below the cuffs)
        return (inside | (d < 0.015)) & (d < 0.05) & (db > thr)
    KWd = dict(a.split("=") for a in sys.argv[5:] if "=" in a); mg = float(KWd.get('margin', 0.05))
    # rest pose AND the solved A-pose (CPU LBS with the same weights): hide only what the cloth covers in both
    GP = xp.pose_points(G, dense_cs(GJ, GW)); XP = xp.pose_points(X, dense_cs(J4, W4))
    cR, cP = covered(G, X, SF, mg), covered(GP, XP, SF, mg)
    upper = (G[:, 2] > 1.12) & (G[:, 2] < 1.33) & (np.abs(G[:, 0]) < 0.2) & (G[:, 1] > -0.02)   # upper back: A-pose LBS bulge
    cov = np.where(upper, cR | cP, cR & cP) | covered(G, XS, HF, 0.03)
    # library shoes have an open throat under the laces: hide the foot below the shoe collar inside the shoe footprint
    if 'hidefoot' in KWd:
        from matplotlib.path import Path as MPath
        hz = float(KWd['hidefoot'])
        for sg in (1, -1):
            sm = np.sign(XS[:, 0]) == sg
            import scipy.spatial as ssp
            hull = ssp.ConvexHull(XS[sm][:, :2]); poly = MPath(XS[sm][hull.vertices][:, :2])
            fm = (np.sign(G[:, 0]) == sg) & (G[:, 2] < hz) & poly.contains_points(G[:, :2])
            cov |= fm
    cov &= G[:, 2] < ZMAX
    ZF = float(dict(a.split("=") for a in sys.argv[5:] if "=" in a).get("zmax_front", 9))   # xmc93: keep the front neck skin (collar ends showed their inside where it was hidden)
    cov &= ~((G[:, 2] >= ZF) & (G[:, 1] < -0.01))
    keep = ~cov[GF].all(1)
    gh = GLB(BODY); ai = pr['indices']; newI = GF[keep].reshape(-1)
    full = gh.get(ai).reshape(-1); full[:len(newI)] = newI; full[len(newI):] = 0
    gh.put(ai, full.reshape(-1, 1)); gh.J['accessors'][ai]['count'] = int(len(newI))
    SRC = OUT + '.hide.glb'; gh.save(SRC)
    print('HIDE body tris', int((~keep).sum()), 'of', len(GF), 'max z of hidden verts', round(float(G[cov, 2].max()), 3))
ga.append(SRC, OUT, gar, images=ims)
if SRC != BODY: import os; os.remove(SRC)
print('DRESS', [(x['name'], len(x['V']), len(x['F'])) for x in gar], '->', OUT)
