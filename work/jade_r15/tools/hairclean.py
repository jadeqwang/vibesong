# hairclean.py TAG : r17. The fitted skin texture has hair baked into it where the drawings show hair over skin (temples, forehead sides, behind the brow tails:
# dashed dark strand marks once the hair mesh does not cover exactly the same place). Every skin texel that some turnaround view sees under hair AND that is darker
# than the skin around it (in texture space) is replaced by smooth skin filled in from its clean neighbours. Edits build/TAG_tex_final.png in place.
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
import nvdiffrast.torch as dr
TAG = sys.argv[1]; st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); S = Scene(f'{W15}/build/r13d_base.npz'); Vb = T(st['Vb']); tri = S.btri.long(); nT = len(tri); skin_t = S.tri_inner < 0.5; nrm = vnormals(Vb, S.ntri)
pt = f'{W15}/build/{TAG}_tex_final.png'; tex = cv2.imread(pt).astype(np.float32) / 255.0; H, W = tex.shape[:2]; RZ = 2048; votes = np.zeros((H, W), np.float32); bestnz = np.full((H, W), -1.0, np.float32); seen = np.zeros((H, W), np.float32)
for v in ('head_front', 'head_q34_l', 'head_q34_r', 'head_profile_l', 'head_profile_r'):
    p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
    t = target(v); clean = defreckle(t['raw'], t['masks'])[0]; hm_ = np.maximum(cv2.dilate(t['other'].astype(np.uint8), np.ones((9, 9), np.uint8)), cv2.dilate(strand_mask(clean, t['eye_in']), np.ones((5, 5), np.uint8))).astype(np.float32)
    eyem = cv2.dilate(t['eye_in'].astype(np.uint8), np.ones((25, 25), np.uint8)).astype(np.float32)
    fn = torch.cross(Vb[tri[:, 1]] - Vb[tri[:, 0]], Vb[tri[:, 2]] - Vb[tri[:, 0]], dim=1); front_t = ((fn @ B.T)[:, 2] > 0); ft = tri[front_t & skin_t].int(); clip, _, _ = project(Vb, cam, RZ); c = clip.clone(); c[:, 1] = -c[:, 1]
    rast, _ = dr.rasterize(ctx(), c[None], ft, (RZ, RZ)); qz = ((Vb - tgt) @ B.T)[:, 2:3].contiguous(); zb, _ = dr.interpolate(qz[None], rast, ft); zb = torch.where(rast[0, ..., 3] > 0, zb[0, ..., 0], torch.full_like(zb[0, ..., 0], -9.0))
    sel = torch.nonzero(skin_t & front_t & (Vb[tri].mean(1)[:, 1] > 1.36))[:, 0]
    cuv = S.buv.reshape(nT, 3, 2)[sel].reshape(-1, 2); cl = torch.cat([cuv * 2 - 1, torch.zeros_like(cuv[:, :1]), torch.ones_like(cuv[:, :1])], 1); ti = torch.arange(len(sel) * 3, device=DEV).reshape(-1, 3).int()
    r2, _ = dr.rasterize(ctx(), cl[None], ti, (H, W)); cov = (r2[0, ..., 3] > 0)
    Pc = Vb[tri[sel]].reshape(-1, 3).contiguous(); Nc = nrm[tri[sel]].reshape(-1, 3).contiguous(); P, _ = dr.interpolate(Pc[None], r2, ti); N, _ = dr.interpolate(Nc[None], r2, ti); P = P[0][cov]; N = F.normalize(N[0][cov], dim=-1)
    _, pix, _ = project(P, cam, 1024); q = (P - tgt) @ B.T; nz = (N @ B.T)[:, 2].cpu().numpy(); ix = (pix[:, 0] * 2).long().clamp(0, RZ - 1); iy = (pix[:, 1] * 2).long().clamp(0, RZ - 1)
    vis = ((q[:, 2] >= zb[iy, ix] - 0.0008).cpu().numpy()) & (nz > 0.25); px = pix.cpu().numpy(); xi = np.clip(px[:, 0].round().astype(int), 0, 1023); yi_ = np.clip(px[:, 1].round().astype(int), 0, 1023)
    hv = vis & (hm_[yi_, xi] > 0.5) & (eyem[yi_, xi] < 0.5); yv, xv = np.nonzero(cov.cpu().numpy()); yt = H - 1 - yv
    nzv = np.where(vis, nz, -1.0); upd = nzv > bestnz[yt, xv]; votes[yt[upd], xv[upd]] = hv[upd]; bestnz[yt[upd], xv[upd]] = nzv[upd]; seen[yt, xv] = 1   # only the view that faces a texel most squarely decides (else lips, nostrils and brows get hit by misregistered side views)
gray = cv2.cvtColor(tex, cv2.COLOR_BGR2GRAY); loc = cv2.GaussianBlur(cv2.morphologyEx(gray, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41))), (0, 0), 6)
mark = cv2.dilate(((votes > 0) & (gray < 0.90 * loc)).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & (seen > 0); good = ((seen > 0) & ~mark & (gray > 0.93 * loc)).astype(np.float32)
fill = np.zeros_like(tex); den = np.zeros((H, W), np.float32)
for sg in (6, 14, 30, 60):
    a_ = cv2.GaussianBlur(tex * good[..., None], (0, 0), sg); d_ = cv2.GaussianBlur(good, (0, 0), sg); use = (den < 1e-3) & (d_ > 0.05); fill[use] = a_[use] / d_[use][:, None]; den[use] = 1
m = cv2.GaussianBlur((mark & (den > 0)).astype(np.float32), (0, 0), 1.0)[..., None]; tex = tex * (1 - m) + fill * m
cv2.imwrite(pt, (tex * 255).clip(0, 255).astype(np.uint8)); print('HAIRCLEAN', TAG, 'texels cleaned', int(mark.sum()), flush=True)
