"""s03_fit.py CFG.json WORKDIR : non-rigid fit of the MakeHuman head (quad topology kept) to the character's face.
Inputs (WORKDIR): Head/Eyes/Teeth/Tongue _V.npy/_F.json/_G.json (bl_dump of s01), mp_mh.json + front_mh_cam.json (MediaPipe on
the MH front render), mp_char.json + front_char_cam.json (MediaPipe on the character render, eyes refined by eye_refine.py),
cfg target_obj (clean face surface of the character, e.g. jade_clean.obj).
Steps:
 1. correspondences: MediaPipe face points (no iris; oval only below the eyes) unprojected onto each front surface; plus the MH
    eye-hole rim loop -> the painted eye outline (arc-length matched from the inner corner).
 2. thin-plate-spline warp (scipy RBFInterpolator, affine + TPS, smoothing) of every vertex: head, eyes, teeth, tongue.
 3. snap: front-visible head vertices inside the target's coverage get the closest-surface displacement; the displacement field
    is diffused over the mesh (sparse Laplacian, soft constraints) so occluded rims (lids, lips, nostrils) follow their skin.
 4. relax: tangential Laplacian smoothing to even out the quads, re-snap; eye rims stay pinned. cfg['relax_iters'] rounds.
Writes WORKDIR/fit/<obj>_V.npy (+ fit_report.json)."""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from geom import *
from mp_idx import *
from scipy.interpolate import RBFInterpolator
import scipy.sparse as sp
from scipy.sparse.linalg import spsolve
CFG = json.load(open(sys.argv[1])); WD = sys.argv[2]; FIT = CFG.get('fit', {})
OUT = os.path.join(WD, 'fit'); os.makedirs(OUT, exist_ok=True)
ld = lambda n: (np.load(os.path.join(WD, n + '_V.npy')), json.load(open(os.path.join(WD, n + '_F.json'))),
                json.load(open(os.path.join(WD, n + '_G.json'))))
HV, HF, HG = ld('Head'); EV, EF, _ = ld('Eyes'); parts = {'Eyes': EV}
for n in ('Teeth', 'Tongue'):
    if os.path.exists(os.path.join(WD, n + '_V.npy')): parts[n] = np.load(os.path.join(WD, n + '_V.npy'))
HT = tris(HF)
TV, TF = load_obj(CFG['target_obj']); TT = tris(TF); TV0 = TV.copy()   # TV0 = raw target (landmark depths)
# Taubin-smooth the target (removes scan steps and the gashes where hair locks were cut out; softens features a little)
_n = FIT.get('target_smooth', 0)
if _n:
    _E = edges(TF); _L = laplacian(len(TV), _E); _deg = np.asarray(_L.diagonal())
    _A = sp.diags(_deg) - _L
    for _ in range(_n):
        for f_ in (0.5, -0.53):
            TV = TV + f_ * ((_A @ TV) / np.maximum(_deg, 1)[:, None] - TV)
rep = {}

def mp3d(mpf, camf, V, T):
    P = np.array(json.load(open(mpf))); c = json.load(open(camf))
    X = c['cx'] + (P[:, 0] - 0.5) * c['ortho']; Z = c['cz'] + (0.5 - P[:, 1]) * c['ortho']
    return front_hit(V, T, np.c_[X, Z]), np.c_[X, Z]
# MH: unproject on head + eyeballs (MP's eye points sit on the lid margin / ball)
allV = np.vstack([HV, EV]); allT = np.vstack([HT, tris(EF) + len(HV)])
M3, M2 = mp3d(os.path.join(WD, 'mp_mh.json'), os.path.join(WD, 'front_mh_cam.json'), allV, allT)
J3, J2 = mp3d(os.path.join(WD, 'mp_char.json'), os.path.join(WD, 'front_char_cam.json'), TV0, TT)
use = set(range(468)) - set(EYE_L) - set(EYE_R)
eyez = M3[[33, 263], 2].mean()
use -= set(i for i in OVAL if M3[i, 2] > eyez - 0.01)        # temples/forehead oval is hair on the character
use = sorted(i for i in use if np.isfinite(M3[i]).all() and np.isfinite(J3[i]).all())
src, dst, wts = [M3[use]], [J3[use]], [np.ones(len(use))]
rep['mp_pairs'] = len(use)

# eye rims: MH eye-hole boundary loops -> painted eye outline (closed curve of the 16 refined MP points, on the target surface)
loops = boundary_loops(HF)
def loop_c(L): return HV[L].mean(0)
margins = eye_margin_loops(HV, HF, EV, EF, FIT.get('margin_tol', 0.003))
eye_loops = [margins[k] for k in ('L', 'R') if k in margins]
sock_all = np.array(sorted(set(margins.get('sock_L', [])) | set(margins.get('sock_R', []))), int)
rep['boundary_loops'] = [(len(L), [round(x, 3) for x in loop_c(L)]) for L in loops]
rim = {}
def arcfrac(P):
    Q = np.vstack([P, P[:1]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; return s / s[-1]
def resample_closed(P, fr, start):
    P = np.roll(P, -start, axis=0); Q = np.vstack([P, P[:1]]); s = arcfrac(P)
    return np.c_[[np.interp(fr, s, Q[:, k]) for k in range(Q.shape[1])]].T
for L in eye_loops:
    side = 'L' if loop_c(L)[0] > 0 else 'R'          # MH +x = subject's left
    idx = EYE_L if side == 'L' else EYE_R
    inner_mp = 362 if side == 'L' else 133
    # character's outline (2D x,z) for this side: same side by sign relative to the face midline
    curve2 = J2[idx]
    mid = J2[[1, 4, 5, 6, 168]][:, 0].mean()
    if (curve2[:, 0].mean() > mid) != (side == 'L'):
        pass
    k0 = idx.index(inner_mp)
    # orient both loops the same way (counter-clockwise in x,z seen from the front)
    def ccw(P2):
        return 0.5 * np.sum(P2[:, 0] * np.roll(P2[:, 1], -1) - np.roll(P2[:, 0], -1) * P2[:, 1]) > 0
    C2 = np.array(curve2)
    if not ccw(C2): C2 = C2[::-1]; k0 = len(C2) - 1 - k0
    L2 = HV[L][:, [0, 2]]; Lo = list(L)
    if not ccw(L2): Lo = Lo[::-1]
    # MH inner corner = rim vertex closest to the nose midline
    st = int(np.argmin(np.abs(HV[Lo][:, 0])))
    Lo = Lo[st:] + Lo[:st]
    tgt2 = resample_closed(C2, arcfrac(HV[Lo][:, [0, 2]])[:-1], k0)
    tgt3 = front_hit(TV0, TT, tgt2)
    ok = np.isfinite(tgt3).all(1)
    inset = FIT.get('rim_inset', 0.0015)        # rim sits just behind the skin surface
    tgt3[:, 1] += inset
    rim[side] = (np.array(Lo)[ok], tgt3[ok])
    src.append(HV[np.array(Lo)[ok]]); dst.append(tgt3[ok]); wts.append(np.full(ok.sum(), 1.0))
rep['eye_rims'] = {k: len(v[0]) for k, v in rim.items()}
S = np.vstack(src); D = np.vstack(dst)
# 1a. similarity (Umeyama, uniform scale) from the MP pairs: keeps the skull/neck proportions of the MH head
def umeyama(X, Y):
    mx, my = X.mean(0), Y.mean(0); Xc, Yc = X - mx, Y - my
    U_, Sg, Vt = np.linalg.svd(Yc.T @ Xc / len(X)); Dm = np.eye(3)
    if np.linalg.det(U_) * np.linalg.det(Vt) < 0: Dm[2, 2] = -1
    R = U_ @ Dm @ Vt; sc = np.trace(np.diag(Sg) @ Dm) / Xc.var(0).sum()
    return sc * R, my - sc * R @ mx
A_, t_ = umeyama(M3[use], J3[use])
sim = lambda P: P @ A_.T + t_
ss = FIT.get('skull_scale', [1.0, 1.0, 1.0])       # optional extra per-axis scale of the skull about the eye centre
ecj = np.nanmean(J3[EYE_L + EYE_R], 0)
def simx(P): Q = sim(P); return ecj + (Q - ecj) * np.array(ss)
rep['similarity_scale'] = float(np.cbrt(np.linalg.det(A_)))
# 1b. TPS on the residual; anchors behind the face (back of the skull, ears, neck) keep the similarity only
Sx = simx(S)
Hs = simx(HV)
face_front = J3[use][:, 1].max() + FIT.get('anchor_behind', 0.03)
anc = np.nonzero(Hs[:, 1] > face_front)[0][::FIT.get('anchor_step', 6)]
neck = np.nonzero(Hs[:, 2] < J3[152, 2] - FIT.get('neck_below_chin', 0.03))[0][::FIT.get('anchor_step', 6)]
anc = np.union1d(anc, neck)
rep['anchors'] = int(len(anc))
SS = np.vstack([Sx, Hs[anc]]); DD = np.vstack([D, Hs[anc]])
okr = np.isfinite(SS).all(1) & np.isfinite(DD).all(1); SS, DD = SS[okr], DD[okr]
_, ui = np.unique(SS.round(6), axis=0, return_index=True); ui = np.sort(ui); SS, DD = SS[ui], DD[ui]
rep['tps_pairs'] = [int(len(SS)), int((~okr).sum())]
rbf = RBFInterpolator(SS, DD - SS, kernel='thin_plate_spline', smoothing=FIT.get('tps_smooth', 1e-5), degree=1)
warp = lambda P: simx(P) + rbf(simx(P))
W = warp(HV)
parts_w = {n: warp(P) for n, P in parts.items()}
res = np.linalg.norm(warp(S) - D, axis=1); rep['tps_resid_mm'] = [float(res.mean() * 1e3), float(res.max() * 1e3)]

# 2. snap + diffuse
E = edges(HF); Lap = laplacian(len(W), E)
surf = Surface(TV, TT)
tmask = TV[:, 1] < np.percentile(TV[:, 1], 100)    # all
pinned = set()
for side, (ids, tg) in rim.items():
    W[ids] = tg; pinned |= set(ids.tolist())
pin = np.array(sorted(pinned))
# only skin that faces the camera on the MakeHuman REST mesh may snap: the mouth bag / inner lips / nostril insides are
# hidden there, and once the fit moves the cheek they could otherwise surface and be pulled onto the target as a patch
_rh = front_hit(HV, HT, HV[:, [0, 2]])
REST_VIS = np.isfinite(_rh[:, 1]) & (HV[:, 1] <= _rh[:, 1] + FIT.get('rest_vis_tol', 0.0015))
def visible(Vx):
    hit = front_hit(Vx, HT, Vx[:, [0, 2]])
    return np.isfinite(hit[:, 1]) & (Vx[:, 1] <= hit[:, 1] + FIT.get('vis_tol', 0.0012))
# coverage of the target in 2D: vertices whose (x,z) hits the target, fade by distance to the target's 2D border
def coverage(Vx):
    return sheet_dist(Vx) > 0
fade_r = FIT.get('fade_r', 0.012)
from scipy.spatial import cKDTree
# usable face sheet of the target, in 2D (x,z): raster of the front-facing triangles (a mask closed by a cone, like
# jade_clean, has no open boundary), holes filled, largest piece; distance to its edge drives the snap fade
from scipy import ndimage as ndi
TN = vnormals(TV, TF); tfront = TN[:, 1] < -FIT.get('target_facing', 0.35)
GR = 0.0005; x0, z0 = TV[:, 0].min() - 0.01, TV[:, 2].min() - 0.01
gw, gh = int((np.ptp(TV[:, 0]) + 0.02) / GR) + 1, int((np.ptp(TV[:, 2]) + 0.02) / GR) + 1
gx, gz = np.meshgrid(x0 + np.arange(gw) * GR, z0 + np.arange(gh) * GR)
TTf = TT[tfront[TT].all(1)]
hit_all = front_hit(TV, TT, np.c_[gx.ravel(), gz.ravel()])[:, 1]
hit_f = front_hit(TV, TTf, np.c_[gx.ravel(), gz.ravel()])[:, 1]
sheet = (np.isfinite(hit_f) & (np.abs(hit_f - hit_all) < 1e-4)).reshape(gh, gw)
sheet = ndi.binary_opening(ndi.binary_fill_holes(ndi.binary_closing(sheet, iterations=4)), iterations=2)
lab, nl = ndi.label(sheet); sheet = lab == (np.bincount(lab.ravel())[1:].argmax() + 1)
sheet_d = ndi.distance_transform_edt(sheet) * GR
def sheet_dist(P):
    i = np.clip(((P[:, 2] - z0) / GR).round().astype(int), 0, gh - 1); j = np.clip(((P[:, 0] - x0) / GR).round().astype(int), 0, gw - 1)
    return sheet_d[i, j]
rep['sheet_px'] = int(sheet.sum())
lam = FIT.get('diffuse_lambda', 1.0)
def snap(Vx, it):
    N = vnormals(Vx, HF)
    C, _ = surf.closest(Vx); TNc = surf.last_n
    # facing judged on the TARGET normal at the closest point (a ridge in the head mesh faces sideways but must still be
    # pulled onto the front-facing target), soft ramp so no step where the cheek turns away
    fac = np.clip((-TNc[:, 1] - FIT.get('facing', 0.1)) / FIT.get('facing_ramp', 0.35), 0, 1)
    vis = visible(Vx) & coverage(Vx) & (fac > 0)
    d2 = sheet_dist(Vx)
    w = np.clip(d2 / fade_r, 0, 1) * vis * fac
    w[pin] = 0; w[sock_all] = 0; w[~REST_VIS] = 0
    D = np.where(w[:, None] > 0, C - Vx, 0)
    wp = np.zeros(len(Vx)); wp[pin] = 1e3
    A = sp.diags(w * 50 + wp) + lam * Lap
    disp = np.zeros_like(Vx)
    for k in range(3): disp[:, k] = spsolve(A.tocsc(), (w * 50)[:] * D[:, k])
    return Vx + disp, w
def relax(Vx, n=5, a=0.5, fixed=None):
    deg = np.asarray(abs(Lap).sum(1)).ravel() / 2
    for _ in range(n):
        N = vnormals(Vx, HF)
        avg = (sp.diags(deg) - Lap) @ Vx / np.maximum(deg, 1)[:, None]
        dlt = avg - Vx; dlt -= (dlt * N).sum(1)[:, None] * N
        dlt[fixed] = 0; Vx = Vx + a * dlt
    return Vx
bnd_all = set(v for L in loops for v in L)
fixed = np.array(sorted(pinned | bnd_all))
W_tps = W.copy()
for it in range(FIT.get('relax_iters', 4)):
    W, w = snap(W, it)
    W = relax(W, FIT.get('relax_n', 4), 0.5, fixed)
W, w = snap(W, 99)
# art direction: soften features the target does not have (realistic nostril undersides, lip edge relief) by smoothing
# the displacement from the snapped surface inside spheres round MP points (cfg fit.soften: [[mp_index, radius_m, iters], ...])
for mi, rad, its in FIT.get('soften', []):
    c = J3[mi]; sel_ = np.nonzero(np.linalg.norm(W - c, axis=1) < rad)[0]
    if not len(sel_): continue
    wt = np.clip(1 - np.linalg.norm(W[sel_] - c, axis=1) / rad, 0, 1) ** 0.5
    fixed_s = np.zeros(len(W), bool); fixed_s[pin] = True
    deg = np.asarray(abs(Lap).sum(1)).ravel() / 2
    for _ in range(int(its)):
        avg = (sp.diags(deg) - Lap) @ W / np.maximum(deg, 1)[:, None]
        dl = (avg - W)[sel_] * wt[:, None] * 0.5; dl[fixed_s[sel_]] = 0; W[sel_] += dl
    rep.setdefault('soften', []).append([mi, rad, its, int(len(sel_))])
if FIT.get('soften'): W, w = snap(W, 100)
rep['snapped_verts'] = int((w > 0).sum())
# symmetry fill: where one side of the face snapped and its mirror partner did not (the target is missing there, e.g. a
# cheek hidden by a hair lock), the partner takes the mirrored position, blended by the weight difference. Mirror plane =
# least-squares plane through the character's midline MP points; partners from the symmetric MakeHuman rest mesh.
if FIT.get('symmetry_fill', 0):
    mids = [i for i in (1, 4, 5, 6, 168, 197, 195, 0, 17, 152, 13, 14, 2, 94, 19, 9, 8, 151) if np.isfinite(J3[i]).all()]
    Pm = J3[mids]; cm_ = Pm.mean(0); _, _, Vt = np.linalg.svd(Pm - cm_); nrm = Vt[2] if abs(Vt[2][0]) > 0.5 else Vt[1]
    nrm = nrm * np.sign(nrm[0])
    kdm = cKDTree(HV * [-1, 1, 1]); dm, partner = kdm.query(HV)
    okp = dm < 1e-4
    mir = lambda P: P - 2 * ((P - cm_) @ nrm)[:, None] * nrm
    gain = (w[partner] - w) * FIT.get('symmetry_fill', 1.0)
    gain = np.where(okp & (gain > 0), np.clip(gain, 0, 1), 0); gain[pin] = 0; gain[sock_all] = 0
    W = W + gain[:, None] * (mir(W[partner]) - W)
    w = np.maximum(w, w[partner] * okp)
    rep['symmetry'] = {'moved': int((gain > 0.05).sum()), 'plane_n': nrm.round(3).tolist(), 'pairs': int(okp.sum())}
# interior follow: verts hidden on the rest mesh (mouth bag, inner lips, nostrils) are only weakly tied to the skin by the
# Laplacian, so where the skin moved back they surface as patches. Give each the inverse-distance mean displacement of its
# 8 nearest visible verts (found in TPS space), then push any that still sit in front of the visible skin behind it.
if FIT.get('interior_follow', 1):
    lipset = np.zeros(len(W), bool); lipset[HG.get('lips', [])] = True   # inner lips are closed by close_mouth below
    vis_i = np.nonzero(REST_VIS)[0]; hid = np.nonzero(~REST_VIS)[0]
    near_kd = cKDTree(W_tps[vis_i]); dd, jj = near_kd.query(W_tps[hid], k=8)
    wt_ = 1 / np.maximum(dd, 1e-4) ** 2; wt_ /= wt_.sum(1, keepdims=True)
    disp_ = (W - W_tps)[vis_i][jj]; W[hid] = W_tps[hid] + (wt_[:, :, None] * disp_).sum(1)
    Tv_ = HT[REST_VIS[HT].all(1)]; pushed = 0
    for _ in range(3):
        h_ = front_hit(W, Tv_, W[hid][:, [0, 2]]); bad_ = np.isfinite(h_[:, 1]) & (W[hid, 1] < h_[:, 1] + 0.0008) & (dd[:, 0] > FIT.get('interior_edge', 0.0))
        if not bad_.any(): break
        W[hid[bad_], 1] = h_[bad_, 1] + FIT.get('interior_clear', 0.002); pushed += int(bad_.sum())
    rep['interior_follow'] = {'hidden': int(len(hid)), 'pushed': pushed}
# close the lips: inner lip verts (MH 'lips' group, not snapped) within close_mouth m of the character's lip seam are pulled
# onto the seam height, so the neutral mouth is shut like the painted one (jawOpen/visemes open it from the seam)
cm = FIT.get('close_mouth', 0)
if cm and 'lips' in HG:
    seam = J3[LIP_IN]; seam = seam[np.isfinite(seam).all(1)]; seam = seam[np.argsort(seam[:, 0])]
    xs, zs = seam[:, 0], seam[:, 2]
    lv = np.array(HG['lips']); lv = lv[w[lv] < 0.5]
    x = W[lv, 0]; inside = (x > xs.min() + 0.001) & (x < xs.max() - 0.001); lv = lv[inside]
    zse = np.interp(W[lv, 0], xs, zs); dz = W[lv, 2] - zse
    near = np.abs(dz) < cm; lv, dz = lv[near], dz[near]
    W[lv, 2] -= dz * FIT.get('close_amount', 0.85)
    rep['mouth_closed_verts'] = int(len(lv))
# eye sockets + eyeballs: per-eye map from the MH rim frame to the fitted rim frame (PCA of each rim: u = long axis,
# n = rim-plane normal pointing out of the face, v = n x u). Extents scale u and v; depth along n scales by
# sqrt(su*sv)*cfg socket_depth. Following the rim plane (yawed with the face curve) keeps the ball inside the head.
def rframe(P):
    c = P.mean(0); _, sv_, Vt = np.linalg.svd(P - c); u, v, n = Vt
    if n[1] > 0: n = -n
    if u[0] < 0: u = -u
    v = np.cross(n, u)
    ext = np.array([np.ptp((P - c) @ u), np.ptp((P - c) @ v)])
    return c, np.array([u, v, n]), ext
EVw = parts_w['Eyes'].copy()
for side in ('L', 'R'):
    if side not in rim: continue
    ids = rim[side][0]
    c0, R0, e0 = rframe(HV[ids]); c1, R1, e1 = rframe(W[ids])
    su, sv = e1 / e0; sn = np.sqrt(su * sv) * FIT.get('socket_depth', 0.8)
    Sd = np.array([su, sv, sn])
    emap = lambda P: c1 + (((P - c0) @ R0.T) * Sd) @ R1
    sv_ = np.array(margins['sock_' + side], int)
    W[sv_] = emap(HV[sv_])
    ev = np.nonzero(EV[:, 0] * (1 if side == 'L' else -1) > 0)[0]
    EVw[ev] = emap(EV[ev])
    rep['eye_map_' + side] = {'scale_uvn': Sd.round(3).tolist(), 'normal': R1[2].round(3).tolist()}
parts_w['Eyes'] = EVw
# teeth + tongue: scale (mouth width ratio) + translation from the MH mouth to the character's, no rotation; then shrunk
# and pushed back until every vertex is at least teeth_clear behind the fitted skin (seen along +Y), so nothing pokes through
mi = [61, 291, 13, 14, 0, 17]
sc_ = np.linalg.norm(J3[291] - J3[61]) / np.linalg.norm(M3[291] - M3[61])
mc0, mc1 = M3[mi].mean(0), J3[mi].mean(0)
for n in ('Teeth', 'Tongue'):
    if n in parts: parts_w[n] = (parts[n] - mc0) * sc_ + mc1
if 'Teeth' in parts_w:
    T_ = parts_w['Teeth']; near = np.abs(T_[:, 0] - J3[13, 0]) < 0.006
    dy = (J3[13, 1] + FIT.get('teeth_behind', 0.003)) - T_[near][:, 1].min()
    for n in ('Teeth', 'Tongue'):
        if n in parts_w: parts_w[n] = parts_w[n] + np.array([0, dy, 0])
    clear = FIT.get('teeth_clear', 0.0015); it_ = 0
    for it_ in range(30):
        TT_ = parts_w['Teeth']; hit = front_hit(W, HT, TT_[:, [0, 2]])
        bad = np.isfinite(hit[:, 1]) & (TT_[:, 1] < hit[:, 1] + clear)
        if not bad.any(): break
        c_ = TT_.mean(0)
        for n in ('Teeth', 'Tongue'):
            if n in parts_w: parts_w[n] = c_ + (parts_w[n] - c_) * np.array([0.97, 1.0, 0.98]) + np.array([0, 0.0005, 0])
    rep['teeth_fit'] = {'iters': it_, 'bad_left': int(bad.sum())}
    rep['teeth'] = {'scale': float(sc_), 'dy_mm': float(dy * 1e3)}
C, dd = surf.closest(W)
m = w > 0.99
rep['snap_err_mm'] = [float(np.linalg.norm(C[m] - W[m], axis=1).mean() * 1e3), float(np.percentile(np.linalg.norm(C[m] - W[m], axis=1), 99) * 1e3)]
np.save(os.path.join(OUT, 'Head_V.npy'), W); np.save(os.path.join(OUT, 'snap_w.npy'), w)
for n, P in parts_w.items(): np.save(os.path.join(OUT, n + '_V.npy'), P)
json.dump({'M3': M3.tolist(), 'J3': J3.tolist(), 'J2': J2.tolist(), 'use': use, 'rim': {k: [v[0].tolist(), v[1].tolist()] for k, v in rim.items()}},
          open(os.path.join(OUT, 'corr.json'), 'w'))
json.dump(rep, open(os.path.join(OUT, 'fit_report.json'), 'w'), indent=1); print(json.dumps(rep))
