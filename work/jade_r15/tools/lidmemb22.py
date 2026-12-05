# lidmemb22.py TAG [side=1] [d0=3] [d1=70] : r21 wave-two eyes. MEMBRANE re-solve after the lid sculpt (lidfit / lidcover / lidwrap on build/TAG_fit.npz, start state
# build/TAG_fit_prelid21.npz). The sculpt pulls the lid rim of the character's right eye ~6 mm forward / inward onto the eyeball cap, but its 4-ring harmonic spread leaves a
# SHELF + fold between the moved lid and the untouched temple / cheek (the "pale polygon" beside the image-left eye), and lidwrap evicts hidden socket vertices to the front.
# Here, in the front camera: outer-surface skin vertices (visible, back-face culled, in the start state from the front or a 3/4 camera) that project d0..d1 px outside the
# drawn opening keep their sculpted image position and get a new DEPTH = thin-plate (bi-Laplacian, edge-length weights) membrane between the sculpted rim (inside d0) and the
# untouched skin (beyond d1), never behind the eyeball cap + margin (active set). Hidden (non-surface) skin vertices that end up in front of the membrane go 1 mm behind it.
# Edits Vb in build/TAG_fit.npz (backup build/TAG_fit_prememb.npz). side: 1 = eye index 1 (x < 0, character's right), 0, or 'both'.
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
import nvdiffrast.torch as dr, geoclean, scipy.sparse as sp, scipy.sparse.linalg as spl, shutil
TAG = sys.argv[1]; Aa = dict(a.split('=') for a in ' '.join(sys.argv[2:]).split() if '=' in a); SIDE = Aa.get('side', '1'); D0 = float(Aa.get('d0', 3)); D1 = float(Aa.get('d1', 70)); MARGIN = float(Aa.get('margin', 0.0006)); HID = float(Aa.get('hid', 0.001))
fp = f'{W15}/build/{TAG}_fit.npz'; bk = f'{W15}/build/{TAG}_fit_prememb.npz'
if not os.path.exists(bk): shutil.copy(fp, bk)
st = dict(np.load(bk)); pre = np.load(f'{W15}/build/{TAG}_fit_prelid21.npz')['Vb'].astype(np.float64); S = Scene(f'{W15}/build/r13d_base.npz'); V0, tri, A, N, _sk = geoclean.topo(); Vb = st['Vb'].astype(np.float64); ec = st['ec']; RZ = 2048
inner = S.tri_inner.cpu().numpy() > 0.5; stri = tri[~inner]; skin_v = np.unique(stri)
def camof(v):
    p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; return dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt), B, tgt
def rast(V, tr, cam, B, tgt, cull=True):
    Vt = T(V.astype(np.float32)); tt = torch.as_tensor(tr, device=Vt.device).long()
    if cull: fn = torch.cross(Vt[tt[:, 1]] - Vt[tt[:, 0]], Vt[tt[:, 2]] - Vt[tt[:, 0]], dim=1); keep = (fn @ B.T)[:, 2] > 0; idx = torch.nonzero(keep)[:, 0]
    else: idx = torch.arange(len(tt), device=Vt.device)
    clip, _, _ = project(Vt, cam, RZ); c = clip.clone(); c[:, 1] = -c[:, 1]; t_ = tt[idx].int().contiguous(); r, _ = dr.rasterize(ctx(), c[None], t_, (RZ, RZ))
    z, _ = dr.interpolate(((Vt - tgt) @ B.T)[:, 2:3].contiguous()[None], r, t_); tid = r[0, ..., 3].long() - 1
    return torch.where(tid >= 0, z[0, ..., 0], torch.full_like(z[0, ..., 0], -9)).cpu().numpy(), np.where(tid.cpu().numpy() >= 0, idx.cpu().numpy()[tid.clamp(min=0).cpu().numpy()], -1)
# outer surface = vertices of skin triangles visible (culled) in the start state from the front or a 3/4 camera
surf = np.zeros(len(Vb), bool)
for v in ('head_front', 'head_q34_l', 'head_q34_r'):
    cam, B, tgt = camof(v); _, tid = rast(pre, stri, cam, B, tgt); u, cnt = np.unique(tid[tid >= 0], return_counts=True); surf[np.unique(stri[u[cnt >= 6]])] = True
cam, B, tgt = camof('head_front'); Bn = B.cpu().numpy().astype(np.float64); tg = tgt.cpu().numpy().astype(np.float64)
# drawn opening (as lidcover) + px distance outside it
raw = target('head_front')['raw']; lm = np.load(f'{W15}/metric/ref/head_front_mp.npy'); hsv = cv2.cvtColor(raw, cv2.COLOR_BGR2HSV).astype(np.float32); ns = (((hsv[..., 1] < 70) & (hsv[..., 2] > 150)) | (hsv[..., 2] < 95)).astype(np.uint8)
RI = [[33, 246, 161, 160, 159, 158, 157, 173, 133, 155, 154, 153, 145, 144, 163, 7], [263, 466, 388, 387, 386, 385, 384, 398, 362, 382, 381, 380, 374, 373, 390, 249]]; ODs = []
for ids in RI:
    m = np.zeros(raw.shape[:2], np.uint8); cv2.fillPoly(m, [np.round(lm[ids, :2]).astype(np.int32)], 1); m2 = m | (cv2.dilate(m, np.ones((7, 7), np.uint8)) & ns); n_, lab = cv2.connectedComponents(m2); ODs.append((lab == lab[int(lm[ids, 1].mean()), int(lm[ids, 0].mean())]).astype(np.uint8))
# eyeball cap depth, max over the fitted gazes (as lidcover)
ze = np.full((RZ, RZ), -9.0, np.float32)
for k in [k for k in st if k.startswith('gaze_') and 'profile' not in k and 'blink' not in k and 'high_front' not in k]:
    Ve = S.eyes(T(ec), T(st['es']), T(st[k])).cpu().numpy(); z_, _ = rast(Ve, S.etri.cpu().numpy(), cam, B, tgt, cull=False); ze = np.maximum(ze, z_)
ze = cv2.dilate(ze, np.ones((5, 5), np.uint8))
_, px, _ = project(T(Vb.astype(np.float32)), cam, 1024); px = px.cpu().numpy()[:, :2]; ix = np.clip(np.round(px[:, 0]).astype(int), 0, 1023); iy = np.clip(np.round(px[:, 1]).astype(int), 0, 1023)
z = (Vb - tg) @ Bn[2]; zcap = ze[np.clip(np.round(px[:, 1] * 2).astype(int), 0, RZ - 1), np.clip(np.round(px[:, 0] * 2).astype(int), 0, RZ - 1)]
isk = np.zeros(len(Vb), bool); isk[skin_v] = True; D = Vb - pre; tot = 0
def capz(Vx):
    _, p_, _ = project(T(Vx.astype(np.float32)), cam, 1024); p_ = p_.cpu().numpy()[:, :2]
    return ze[np.clip(np.round(p_[:, 1] * 2).astype(int), 0, RZ - 1), np.clip(np.round(p_[:, 0] * 2).astype(int), 0, RZ - 1)]
for e in ([0, 1] if SIDE == 'both' else [int(SIDE)]):
    od = ODs[1 - e]   # ec[0] is x > 0 = image right; mediapipe RI[0] = image left
    dout = cv2.distanceTransform(1 - od, cv2.DIST_L2, 5)[iy, ix]; near = np.linalg.norm(Vb - ec[e], axis=1) < 0.06
    F = isk & surf & near & (dout >= D0) & (dout <= D1); fi = np.nonzero(F)[0]
    if not len(fi): print('LIDMEMB', TAG, 'eye', e, 'no free verts'); continue
    Ac = A.tocoo(); wl = 1.0 / np.maximum(np.linalg.norm(pre[Ac.row] - pre[Ac.col], axis=1), 2e-4); Wm = sp.csr_matrix((wl, (Ac.row, Ac.col)), shape=A.shape); L = sp.diags(1.0 / np.asarray(Wm.sum(1)).ravel()) @ (sp.diags(np.asarray(Wm.sum(1)).ravel()) - Wm)
    far = isk & surf & near & (dout > D1); nb = np.asarray((A[fi].sum(0))).ravel() > 0; rows = np.nonzero(F | (nb & far))[0]; fixed = np.zeros(len(Vb), bool); D0_ = D.copy()
    for it in range(6):
        fr = np.nonzero(F & ~fixed)[0]; kn = np.ones(len(Vb), bool); kn[fr] = False; Lr = L[rows].tocsc(); Af = Lr[:, fr]; M = (Af.T @ Af + 1e-9 * sp.eye(len(fr))).tocsc(); lu = spl.splu(M)
        for c in range(3): D[fr, c] = lu.solve(Af.T @ (-Lr[:, np.nonzero(kn)[0]] @ D[kn, c]))
        Vx = pre + D; zc_ = capz(Vx); zx = (Vx - tg) @ Bn[2]; bad = F & ~fixed & (zc_ > -1) & (zx < zc_ + MARGIN)
        if not bad.any(): break
        D[bad] += (zc_[bad] + MARGIN - zx[bad])[:, None] * Bn[2][None]; fixed |= bad
    tot += len(fi); dm = np.linalg.norm((D - D0_)[fi], axis=1) * 1000; print('LIDMEMB', TAG, 'eye', e, 'membrane verts', len(fi), 'cap-clamped', int(fixed.sum()), 'change vs sculpt mm p50 %.2f p95 %.2f max %.2f | final move from start mm p50 %.2f max %.2f' % (*np.percentile(dm, [50, 95]), dm.max(), np.median(np.linalg.norm(D[fi], axis=1)) * 1000, np.linalg.norm(D[fi], axis=1).max() * 1000), flush=True)
Vn = pre + D; _, px, _ = project(T(Vn.astype(np.float32)), cam, 1024); px = px.cpu().numpy()[:, :2]; ix = np.clip(np.round(px[:, 0]).astype(int), 0, 1023); iy = np.clip(np.round(px[:, 1]).astype(int), 0, 1023)
# hidden skin vertices in front of the new surface -> HID behind it
st_tri = stri[surf[stri].all(1)]; zsurf, _ = rast(Vn, st_tri, cam, B, tgt); zs_v = zsurf[np.clip(np.round(px[:, 1] * 2).astype(int), 0, RZ - 1), np.clip(np.round(px[:, 0] * 2).astype(int), 0, RZ - 1)]
nearany = np.min([np.linalg.norm(Vb - ec[e], axis=1) for e in ([0, 1] if SIDE == 'both' else [int(SIDE)])], 0) < 0.05; zc = (Vn - tg) @ Bn[2]
hid = isk & ~surf & nearany & (zs_v > -1) & (zc > zs_v - HID) & ((ODs[0] | ODs[1])[iy, ix] == 0)
Vn[hid] += (zs_v[hid] - HID - zc[hid])[:, None] * Bn[2][None]
print('LIDMEMB', TAG, 'hidden verts sent behind the membrane', int(hid.sum()), 'max mm %.2f' % ((zc[hid] - zs_v[hid] + HID).max() * 1000 if hid.any() else 0), flush=True)
st['Vb'] = Vn.astype(st['Vb'].dtype); np.savez(fp, **st)
