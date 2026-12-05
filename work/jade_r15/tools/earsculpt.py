# earsculpt.py TAG [k=v ...] : r19 ear relief sculpt on the MakeHuman 'ears' vertex group (w_ears > 0.5, 313 verts a side; vertices move, topology fixed).
# Edits Vb in build/TAG_fit.npz (the input is kept once as TAG_fit_presculpt.npz; re-runs always start from that backup). Run after prep18.sh, before build17.sh.
# Per ear:
#  1 REBUILD  the clean base ear (r13d_base Body/V) is carried into the fitted ear's frame by the least-squares affine map base -> fit; the fit's own
#             deviation from it is kept only as a low-passed field (screened Laplacian, weight lam), so the fitted position / size / outline stay and the crumple goes.
#  2 FAIR     Taubin smoothing of the ear surface (no shrink): the low-poly kinks of the outline (pointed top, lobe corner) and the flat tragus flap soften.
#  3 RELIEF   in the ear's own frame (n = outward normal of the ear plane, (u, v) = in-plane back / up, mm): hollows are deepened along -n by a field of (u, v) only,
#             so front and back skin of the thin ear move together (no self-intersection): gain x the depth below a smooth membrane, plus authored brushes
#             (concha bowl, cymba, scapha groove behind the antihelix, fossa between the antihelix fork; lobe rounding). The rim never rises, so the outline holds.
#  4 GUARD    every ear vertex is pulled back to within `lim` mm of where it was IN THE PLANE (u, v) of the ear (depth is free), the skin around the ear follows
#             (harmonic over 3 rings), and the outline shift against the input is measured in the front / 3-4 / profile cameras (printed, mm).
# Debug sheet: log/earsculpt_TAG.jpg (grey renders before / after: front, 3/4, ear-normal view with the (u, v) mm grid, profile, rear).
import sys, os, shutil; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
import geoclean, scipy.sparse as sp, scipy.sparse.linalg as spl
import nvdiffrast.torch as dr
TAG = sys.argv[1]; Aa = dict(a.split('=') for a in sys.argv[2:] if '=' in a)
def par(k, d, side=''): return float(Aa.get(k + side, Aa.get(k, d)))
fp = f'{W15}/build/{TAG}_fit.npz'; bk = f'{W15}/build/{TAG}_fit_presculpt.npz'
if not os.path.exists(bk): shutil.copy(fp, bk)
st = dict(np.load(bk)); S = Scene(f'{W15}/build/r13d_base.npz'); b = S.D['Body']; V0, tri, A, N0, skin_t = geoclean.topo(); ear_all = b['w_ears'] > 0.5
Vin = st['Vb'].astype(np.float64); V = Vin.copy(); deg = np.asarray(A.sum(1)).ravel(); Lg = sp.diags(deg) - A; used = np.abs(N0).sum(1) > 0
def vnorm(P):
    fn = np.cross(P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]]); N = np.zeros_like(P)
    for k in range(3): np.add.at(N, tri[skin_t][:, k], fn[skin_t])
    return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)
def frame(P, sx):
    """ear frame from the ear vertices P: centre, n (outward), au (towards the back of the head), av (up); all in the ear plane"""
    c = P.mean(0); w, U = np.linalg.eigh(np.cov((P - c).T)); n = U[:, 0] * np.sign(U[0, 0] * sx); av = np.array([0, 1.0, 0]); av = av - (av @ n) * n; av /= np.linalg.norm(av); au = np.cross(av, n); au *= -np.sign(au[2])
    return c, n, au, av
def kreg(xy_src, val, xy_q, sig):
    d2 = ((xy_q[:, None] - xy_src[None]) ** 2).sum(-1); w = np.exp(-d2 / (2 * sig * sig)); return (w @ val) / (w.sum(1) + 1e-9)
def bump(u, v, u0, v0, su, sv, rot=0.0):
    c_, s_ = np.cos(np.radians(rot)), np.sin(np.radians(rot)); a = (u - u0) * c_ + (v - v0) * s_; b_ = -(u - u0) * s_ + (v - v0) * c_; return np.exp(-0.5 * ((a / su) ** 2 + (b_ / sv) ** 2))
FR = {}
def sil(Vx, cam, R=2048):
    clip, pix, _ = project(T(Vx.astype(np.float32)), cam, 1024); c_ = clip.clone(); c_[:, 1] = -c_[:, 1]; rast, _ = dr.rasterize(ctx(), c_[None], S.btri.int(), (R, R)); return (rast[0, ..., 3] > 0).cpu().numpy(), pix.cpu().numpy() * (R / 1024)
def fcam(v):
    p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1])
    _, pq, _ = project(torch.stack([T(st['camt_' + v]), T(st['camt_' + v]) + 0.01 * B[0]]), cam, 1024); return cam, 10.0 / (float((pq[1] - pq[0]).norm()) * 2)     # camera, mm per pixel at 2048
SD = np.full(len(V0), 99.0)     # mm from each vertex to the head silhouette of the INPUT mesh in the primary views (front, 3/4 of its side): small = an outline vertex
for v in ('head_front', 'head_q34_l', 'head_q34_r'):
    cam, mmpp = fcam(v); m0, px = sil(Vin, cam); dt = cv2.distanceTransform(m0.astype(np.uint8), cv2.DIST_L2, 5) * mmpp; dv = dt[px[:, 1].astype(int).clip(0, 2047), px[:, 0].astype(int).clip(0, 2047)]
    ok = np.ones(len(V0), bool) if v == 'head_front' else (V0[:, 0] > 0) == ('_l' in v); SD = np.where(ok, np.minimum(SD, dv), SD)
for side, sx in (('L', 1), ('R', -1)):
    e = ear_all & (V0[:, 0] * sx > 0); ie = np.nonzero(e)[0]; P = V0[e]; Q = V[e]
    # 1 rebuild from the clean base ear
    X = np.c_[P, np.ones(len(P))]; M = np.linalg.lstsq(X, Q, rcond=None)[0]
    zone = geoclean.grow(e, A, 1) & used; Xz = np.c_[V0, np.ones(len(V0))] @ M; D = V - Xz; lam = par('lam', 6.0, side)
    Lee = Lg[ie][:, ie]; Leo = Lg[ie][:, np.nonzero(~e)[0]]; Do = D[~e]
    # screened smoothing of the residual on the ear, surrounding skin fixed: (I + lam L) D' = D  (rows of ear vertices; non-ear neighbours enter as known values)
    Dn = np.asarray(spl.spsolve((sp.identity(len(ie)) + lam * Lee).tocsc(), D[ie] - lam * (Leo @ Do)))
    keep = par('keep', 0.0, side); V[ie] = Xz[ie] + Dn * (1 - keep) + D[ie] * keep
    # 2 fairing (Taubin lambda / mu), ear vertices only
    for _ in range(int(par('fair', 2, side))):
        for f_ in (0.5, -0.53):
            V[ie] = V[ie] + f_ * (((A @ V) / np.maximum(deg, 1)[:, None])[ie] - V[ie])
    # 3 relief in the ear frame
    c, n, au, av = frame(Vin[e], sx); FR[side] = (c, n, au, av)
    uvw = lambda P_: np.stack([(P_ - c) @ au, (P_ - c) @ av, (P_ - c) @ n], 1) * 1000.0     # mm
    q = uvw(V[ie]); nn = vnorm(V)[ie]; frontf = (nn @ n) > 0.25
    ws = kreg(q[frontf, :2], q[frontf, 2], q[:, :2], par('msig', 7.0, side)); det = np.minimum(q[:, 2] - ws, 0) * frontf
    dlt = (par('gain', 1.8, side) - 1) * kreg(q[frontf, :2], det[frontf], q[:, :2], par('dsig', 1.5, side))
    u, v = q[:, 0], q[:, 1]; hu = np.ptp(q[:, 0]); hv = np.ptp(q[:, 1]); un = (u - q[:, 0].min()) / hu; vn = (v - q[:, 1].min()) / hv     # un: 0 front .. 1 back ; vn: 0 lobe .. 1 top
    for nm, (u0, v0, su, sv, rot, mm) in BR.items() if (BR := {
        'concha': (0.33, 0.44, 0.10, 0.10, 0, par('concha', 2.5, side)),      # the bowl in front of the ear canal
        'cymba':  (0.40, 0.62, 0.09, 0.06, 20, par('cymba', 1.0, side)),      # upper bowl under the helix root
        'scapha': (0.74, 0.60, 0.05, 0.20, -12, par('scapha', 1.4, side)),    # groove between helix rim and antihelix
        'fossa':  (0.50, 0.80, 0.10, 0.05, 15, par('fossa', 1.3, side)),      # triangular fossa between the legs of the antihelix fork
    }) else ():
        dlt = dlt - mm * bump(un, vn, u0, v0, su, sv, rot)
    V[ie] = V[ie] + (dlt / 1000.0)[:, None] * n[None]
    # 3b outline rounding in the ear plane: the outline vertices (seen along n) are moved radially onto a low-order Fourier curve r(theta) fitted to them (K harmonics: no
    #    pointed top, no lobe corner); the rim tube behind / inside them follows by the same radial shift, faded towards the middle of the ear. Shift capped at rmax mm.
    K = int(par('round', 8, side))
    if K > 0:
        q = uvw(V[ie]); te = tri[e[tri].all(1)]; loc = -np.ones(len(V0), int); loc[ie] = np.arange(len(ie)); sc_ = 10.0; o_ = q[:, :2].min(0) - 3
        msk = np.zeros((int((np.ptp(q[:, 1]) + 6) * sc_), int((np.ptp(q[:, 0]) + 6) * sc_)), np.uint8); pp_ = ((q[:, :2] - o_) * sc_).astype(np.int32)
        for t_ in te: cv2.fillConvexPoly(msk, pp_[loc[t_]], 1)
        dti = cv2.distanceTransform(msk, cv2.DIST_L2, 5) / sc_; din = dti[pp_[:, 1].clip(0, msk.shape[0] - 1), pp_[:, 0].clip(0, msk.shape[1] - 1)]     # mm inside the ear outline (n view)
        ys_, xs_ = np.nonzero(msk); cc = np.array([xs_.mean(), ys_.mean()]) / sc_ + o_; rel = q[:, :2] - cc; th = np.arctan2(rel[:, 1], rel[:, 0]); rr = np.linalg.norm(rel, axis=1)
        unq = (q[:, 0] - q[:, 0].min()) / np.ptp(q[:, 0]); free = np.clip((unq - 0.22) / 0.15, 0, 1)        # the front edge joins the cheek: not an outline, left alone
        io = np.nonzero(din < 0.7)[0]; io = io[np.argsort(th[io])]; x = q[io, :2].copy(); fo = free[io]; ar = lambda x_: 0.5 * abs(np.sum(x_[:, 0] * np.roll(x_[:, 1], -1) - np.roll(x_[:, 0], -1) * x_[:, 1])); a0_ = ar(x)
        for _ in range(K):      # closed-chain fairing (uniform Laplacian on the ordered outline), front edge pinned
            x = x + 0.5 * fo[:, None] * (0.5 * (np.roll(x, 1, 0) + np.roll(x, -1, 0)) - x)
        x = cc + (x - cc) * (1 + (np.sqrt(a0_ / ar(x)) - 1) * fo[:, None])      # the fairing shrinks the outline: scale it back to the same area
        dv = x - q[io, :2]; dn_ = np.linalg.norm(dv, axis=1); dv = dv * np.minimum(1, par('rmax', 1.3, side) / np.maximum(dn_, 1e-9))[:, None]; dr_ = np.linalg.norm(dv, axis=1); ol = io
        dth = np.angle(np.exp(1j * (th[:, None] - th[io][None]))); wk = np.exp(-0.5 * (dth / np.radians(par('rsig', 4.0, side))) ** 2); dvv = (wk @ dv) / (wk.sum(1) + 1e-6)[:, None]
        rol = (wk @ rr[io]) / (wk.sum(1) + 1e-6); wr = np.clip((rr / np.maximum(rol, 1e-6) - 0.72) / 0.2, 0, 1) * (wk.sum(1) > 0.05) * free
        dvv[io] = dv; wr[io] = 1; q[:, :2] += dvv * wr[:, None]; V[ie] = c + (q[:, 0:1] * au + q[:, 1:2] * av + q[:, 2:3] * n) / 1000.0
        print('EARSCULPT', side, 'outline rounding: verts', len(ol), 'radial shift mm rms %.2f max %.2f' % (np.sqrt((dr_ ** 2).mean()), np.abs(dr_).max()), flush=True)
    # 4 guard: in-plane position within lim mm of the input ear
    q1 = uvw(V[ie]); q0 = uvw(Vin[ie]); d = q1[:, :2] - q0[:, :2]; r = np.linalg.norm(d, axis=1); lim = par('lim', 1.4, side); s_ = np.minimum(1, lim / np.maximum(r, 1e-9)); q1[:, :2] = q0[:, :2] + d * s_[:, None]
    V[ie] = c + (q1[:, 0:1] * au + q1[:, 1:2] * av + q1[:, 2:3] * n) / 1000.0
    # outline vertices (near the silhouette of a primary view) stay within lim mm in 3D and nothing rises more than `rise` mm above the input along n; interior vertices are free in depth
    wfree = np.clip((SD[ie] - par('sd0', 2.0, side)) / (par('sd1', 5.0, side) - par('sd0', 2.0, side)), 0, 1); lim3 = par('lim3', 0.8, side) + wfree * 20.0
    for _ in range(2):
        dd_ = (V[ie] - Vin[ie]) * 1000; r3 = np.linalg.norm(dd_, axis=1); dd_ = dd_ * np.minimum(1, lim3 / np.maximum(r3, 1e-9))[:, None]; up = dd_ @ n; dd_ = dd_ - np.clip(up - par('rise', 0.5, side), 0, None)[:, None] * n[None]; V[ie] = Vin[ie] + dd_ / 1000
        if _ == 0:
            Dd = V - Vin; Dd[ie] = 0.5 * Dd[ie] + 0.5 * ((A @ Dd) / np.maximum(deg, 1)[:, None])[ie]; V = Vin + Dd
    # the clamps bias the outline inwards (the ear silhouette shrinks, IoU drops): take the mean radial shift of the outline vertices out again (+ `grow` mm), so the outline is faired, not shrunk
    rad = Vin[ie] - c; rad /= np.linalg.norm(rad, axis=1, keepdims=True); wo = 1 - wfree
    for _ in range(3):
        mr = float((((V[ie] - Vin[ie]) * rad).sum(1) * wo).sum() / wo.sum()); V[ie] = V[ie] + ((par('grow', 0.5, side) / 1000.0 - mr) * wo)[:, None] * rad
        dd_ = (V[ie] - Vin[ie]) * 1000; r3 = np.linalg.norm(dd_, axis=1); V[ie] = Vin[ie] + dd_ * np.minimum(1, lim3 / np.maximum(r3, 1e-9))[:, None] / 1000
    print('EARSCULPT', side, 'outline verts (3D-guarded)', int((wfree < 0.5).sum()), 'mean radial shift removed mm %.2f' % (mr * 1000))
    ring = geoclean.grow(e, A, 3) & ~ear_all & used; Dd = V - Vin; Dd[ring] = 0; Dd = geoclean.harmonic(Dd, ring, A); V = Vin + Dd
    mv = np.linalg.norm(V[ie] - Vin[ie], axis=1) * 1000
    print('EARSCULPT', side, 'verts', len(ie), 'frame n', n.round(3), 'size mm u %.1f v %.1f' % (hu, hv), '| moved mm p50 %.2f max %.2f | in-plane clipped %d | depth change mm min %.2f max %.2f' % (np.median(mv), mv.max(), int((r > lim).sum()), (q1[:, 2] - q0[:, 2]).min(), (q1[:, 2] - q0[:, 2]).max()),
          '| centre', V[ie].mean(0).round(4), 'bbox', V[ie].min(0).round(4), V[ie].max(0).round(4), flush=True)
st['Vb'] = V.astype(st['Vb'].dtype); np.savez(fp, **st)
# outline guard in the drawing cameras: silhouette of the whole head, old vs new, inside the ear box
for v in ('head_front', 'head_q34_l', 'head_q34_r', 'head_profile_l', 'head_profile_r'):
    cam, mmpp = fcam(v); m0, px = sil(Vin, cam); m1, _ = sil(V, cam)
    for side, sx in (('L', 1), ('R', -1)):
        if ('_l' in v and sx < 0) or ('_r' in v and sx > 0): continue
        pe = px[ear_all & (V0[:, 0] * sx > 0)]; x0, y0 = (pe.min(0) - 12).astype(int).clip(0, 2047); x1, y1 = (pe.max(0) + 12).astype(int).clip(0, 2047); a0 = m0[y0:y1, x0:x1].astype(np.uint8); a1 = m1[y0:y1, x0:x1].astype(np.uint8)
        e0 = a0 - cv2.erode(a0, np.ones((3, 3), np.uint8)); e1 = a1 - cv2.erode(a1, np.ones((3, 3), np.uint8)); e0[[0, -1]] = 0; e0[:, [0, -1]] = 0; e1[[0, -1]] = 0; e1[:, [0, -1]] = 0
        if e0.sum() < 5 or e1.sum() < 5: continue
        d0 = cv2.distanceTransform(1 - e0, cv2.DIST_L2, 5); dd = d0[e1 > 0] * mmpp; iou = (a0 & a1).sum() / max((a0 | a1).sum(), 1)
        print('EARSCULPT outline', v, side, 'shift mm p50 %.2f p95 %.2f max %.2f | box IoU %.4f | area %+.1f %%' % (np.median(dd), np.percentile(dd, 95), dd.max(), iou, 100.0 * (float(a1.sum()) - float(a0.sum())) / float(a0.sum())), flush=True)
# debug sheet
from r15lib import shot_to_cam
rows = []
for Vx in (Vin, V):
    Vt = T(Vx.astype(np.float32)); nrm = vnormals(Vt, S.ntri); tiles = []
    for side, sx in (('L', 1),) if 'sheetboth' not in sys.argv else (('L', 1), ('R', -1)):
        c, n, au, av = FR[side]; yn = float(np.degrees(np.arctan2(n[0], n[2])))
        for yw, grid in ((0, 0), (22 * sx, 0), (yn, 1), (90 * sx, 0), (150 * sx, 0)):
            cam = shot_to_cam(dict(yaw=yw, pitch=-4 if not grid else float(np.degrees(np.arcsin(n[1]))), roll=0, target=[float(x) for x in c], ortho=0.085)); clip, pix, _ = project(Vt, cam, 1024); c_ = clip.clone(); c_[:, 1] = -c_[:, 1]; Bc = cam_basis(cam['yaw'], cam['pitch'], cam['roll'])
            fnz = (torch.cross(Vt[S.btri[:, 1]] - Vt[S.btri[:, 0]], Vt[S.btri[:, 2]] - Vt[S.btri[:, 0]], dim=1) @ Bc.T)[:, 2]; t2 = S.btri[fnz > 0].int(); R = 640
            rast, _ = dr.rasterize(ctx(), c_[None], t2, (R, R)); nv, _ = dr.interpolate((nrm @ Bc.T)[None], rast, t2); nv = F.normalize(nv, dim=-1)[0]
            lit = 0.22 + 0.78 * (nv @ F.normalize(T([0.35, 0.5, 0.75]), dim=0)).clamp(0, 1); im = (lit.cpu().numpy()[..., None] * np.array([205, 205, 205])).astype(np.uint8); im[(rast[0, ..., 3] <= 0).cpu().numpy()] = 60
            if grid:
                e = ear_all & (V0[:, 0] * sx > 0); q = np.stack([(Vin[e] - c) @ au, (Vin[e] - c) @ av], 1); lo = q.min(0); hi = q.max(0)
                for k in range(11):
                    for (a_, b_) in (((lo[0] + (hi[0] - lo[0]) * k / 10, lo[1]), (lo[0] + (hi[0] - lo[0]) * k / 10, hi[1])), ((lo[0], lo[1] + (hi[1] - lo[1]) * k / 10), (hi[0], lo[1] + (hi[1] - lo[1]) * k / 10))):
                        pts = T(np.stack([c + a_[0] * au + a_[1] * av + 0.02 * n, c + b_[0] * au + b_[1] * av + 0.02 * n]).astype(np.float32)); _, pp, _ = project(pts, cam, 1024); pp = (pp.cpu().numpy() * R / 1024).astype(int)
                        cv2.line(im, tuple(pp[0]), tuple(pp[1]), (0, 200, 255) if k % 5 == 0 else (0, 120, 160), 1)
            tiles.append(im)
    rows.append(np.hstack(tiles))
os.makedirs(f'{W15}/log', exist_ok=True); cv2.imwrite(f'{W15}/log/earsculpt_{TAG}.jpg', np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 90])
