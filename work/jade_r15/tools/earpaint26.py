# earpaint26.py solve SRC [k=v] | apply TAG [k=v] | gain SRC [k=v] : r23 ear2. CLEAN ear albedo: the ear uv zone (faces of vertex group 'ears' of the FINAL mesh, build/SRC_base.npz) is
# repainted to one clean skin tone (robust tone of the lit, clean ear texels of SRC's own texture) times a CAVITY term computed from the mesh (horizon occlusion of each vertex against
# the skin within `rad`: concha / fossa / behind-the-ear crease go darker and warmer), replacing the r21 stack on the ear (authored base x frozen gain ear22_gain_m1 x tragus23: brown
# blotches in the concha, streaks at the ear root). Frozen file R26_EARPAINT (default build/ear26_paint.npz): rgb patch (BGR, texture values), mask (soft, from the ear weight), org.
#   solve SRC : build the patch from SRC (base npz + tex_final).           k=v: rad=0.012 k=0.75 warm=0.25 tone=1.0 edge=0.35
#   gain SRC  : SRC = a build that APPLIED the patch: one global + very-low-frequency (uv blur `wide`) drawn / render tone gain folded into the patch (front, 3/4 l, 3/4 r, profiles).
#   apply TAG : texture step AFTER earpaint22 / tragus23 (it replaces their ear texels) and BEFORE neckalb24 / neckalpha21; alpha (if any) kept.
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
import numpy as np, cv2
W15 = '/home/jade/Documents/vibesong/work/jade_r15'; MODE, TAG = sys.argv[1], sys.argv[2]; A_ = dict(a.split('=') for a in sys.argv[3:] if '=' in a); fa = lambda k, d: float(A_.get(k, d))
GP = os.environ.get('R26_EARPAINT', f'{W15}/build/ear26_paint.npz'); pt = f'{W15}/build/{TAG}_tex_final.png'
if MODE == 'apply':
    g = np.load(GP); tex = cv2.imread(pt, cv2.IMREAD_UNCHANGED).astype(np.float32); m = g['mask'].astype(np.float32)[..., None]; y0, x0 = g['org']; h, w = m.shape[:2]
    if not os.path.exists(pt.replace('.png', '_preear26.png')): cv2.imwrite(pt.replace('.png', '_preear26.png'), tex.astype(np.uint8))
    sub = tex[y0:y0 + h, x0:x0 + w, :3]; tex[y0:y0 + h, x0:x0 + w, :3] = sub * (1 - m) + g['rgb'].astype(np.float32) * m
    if 'alpha' in g:   # view-gated front shadow of the ear -> neck mask file (real build: neckalpha21 copies it into the alpha last) and the alpha channel if the texture already has one (fast loop)
        al = 255.0 * (1 - g['alpha'].astype(np.float32)); pm = f'{W15}/build/{TAG}_neckmask.png'
        if os.path.exists(pm): nmk = cv2.imread(pm, 0).astype(np.float32); nmk[y0:y0 + h, x0:x0 + w] = nmk[y0:y0 + h, x0:x0 + w] * (1 - m[..., 0]) + al * m[..., 0]; cv2.imwrite(pm, nmk.clip(0, 255).astype(np.uint8))
        if tex.shape[2] == 4: tex[y0:y0 + h, x0:x0 + w, 3] = tex[y0:y0 + h, x0:x0 + w, 3] * (1 - m[..., 0]) + al * m[..., 0]
    cv2.imwrite(pt, tex.clip(0, 255).astype(np.uint8))
    print('EARPAINT26 apply', TAG, 'texels', int((m > 0.5).sum()), os.path.basename(GP), flush=True); sys.exit()
from fitlib import *
import nvdiffrast.torch as dr
from scipy.spatial import cKDTree
B_ = np.load(f'{W15}/build/{TAG}_base.npz', allow_pickle=True); V = B_['Body/V'].astype(np.float64); tri = B_['Body/tri'].astype(np.int64); tl = B_['Body/tri_loop'].astype(np.int64); luv = B_['Body/loop_uv'].astype(np.float32); we = B_['Body/w_ears'].astype(np.float32)
fn = np.cross(V[tri[:, 1]] - V[tri[:, 0]], V[tri[:, 2]] - V[tri[:, 0]]); N = np.zeros_like(V)
for k in range(3): np.add.at(N, tri[:, k], fn)
N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
tex = cv2.imread(pt, cv2.IMREAD_UNCHANGED); H, Wd = tex.shape[:2]
sel = np.nonzero((we[tri] > 0.02).any(1))[0]; cuv = T(luv[tl[sel]].reshape(-1, 2)); cl = torch.cat([cuv * 2 - 1, torch.zeros_like(cuv[:, :1]), torch.ones_like(cuv[:, :1])], 1); ti = torch.arange(len(sel) * 3, device=DEV).reshape(-1, 3).int()
r2, _ = dr.rasterize(ctx(), cl[None], ti, (H, Wd)); covt = (r2[0, ..., 3] > 0).cpu().numpy()
def texel(attr): a, _ = dr.interpolate(T(attr.astype(np.float32))[tri[sel]].reshape(len(sel) * 3, -1).contiguous()[None], r2, ti); return a[0].cpu().numpy()
if MODE == 'solve':
    # cavity: horizon occlusion per ear vertex = mean over skin points within rad of max(0, sin(elevation above the tangent plane)), distance-weighted
    ev = np.nonzero(we > 0.01)[0]; kd = cKDTree(V); rad = fa('rad', 0.012); occ = np.zeros(len(V))
    for i in ev:
        nb = np.array(kd.query_ball_point(V[i], rad)); d = V[nb] - V[i]; r = np.linalg.norm(d, axis=1); ok = r > 1e-5
        if ok.sum() < 3: continue
        s = np.clip((d[ok] @ N[i]) / r[ok], 0, 1); wgt = 1 - r[ok] / rad; occ[i] = (s * wgt).sum() / wgt.sum()
    e = np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]); import scipy.sparse as sp
    As = sp.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(V),) * 2).tocsr(); As = ((As + As.T) > 0).astype(np.float64); deg = np.maximum(np.asarray(As.sum(1)).ravel(), 1)
    for _ in range(2): occ = 0.5 * occ + 0.5 * (As @ occ) / deg
    occ = np.clip((occ - fa('o0', 0.06)) / (fa('o1', 0.42) - fa('o0', 0.06)), 0, 1); occ = occ * occ * (3 - 2 * occ)
    O = np.zeros((H, Wd), np.float32); Wm = np.zeros((H, Wd), np.float32); O[covt] = texel(occ[:, None])[covt][:, 0]; Wm[covt] = texel(we[:, None])[covt][:, 0]; O = np.flipud(O).copy(); Wm = np.flipud(Wm).copy(); cv_ = np.flipud(covt).copy()
    # clean tone: ear texels of the current texture that are bright and not brown (upper luminance half, low occlusion)
    cur = tex[..., :3].astype(np.float32); lum = cur @ np.array([0.11, 0.59, 0.30], np.float32); z = cv_ & (Wm > 0.6) & (O < 0.15); thr = np.percentile(lum[z], 55); tone = np.median(cur[z & (lum > thr)], axis=0) * fa('tone', 1.0)
    k = fa('k', 0.75); warm = fa('warm', 0.25); rgbk = np.array([1 + warm, 1.0, 1 - 1.6 * warm], np.float32)   # BGR: blue falls fastest, red slowest = warm cavity
    P = tone[None, None] * np.exp(-k * O[..., None] * rgbk[None, None])
    # dilate the patch into the uv gutter so mips / bilinear do not pull the old paint in
    Pd = P.copy(); cvf = cv_.astype(np.float32)
    for sg in (1.5, 3.0): b = cv2.GaussianBlur(P * cvf[..., None], (0, 0), sg) / np.maximum(cv2.GaussianBlur(cvf, (0, 0), sg), 1e-4)[..., None]; fill = (~cv_) & (cv2.GaussianBlur(cvf, (0, 0), sg) > 0.02); Pd[fill & (Pd.sum(2) == P.sum(2))] = b[fill & (Pd.sum(2) == P.sum(2))]
    ed = fa('edge', 0.35); M = np.clip(Wm / ed, 0, 1); M = M * M * (3 - 2 * M); M = np.maximum(M, cv2.dilate(M, np.ones((5, 5), np.uint8)) * (~cv_))   # soft at the ear root (weight ramp), gutter included
    ys, xs = np.nonzero(M > 0.004); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    np.savez(GP, rgb=Pd[y0:y1, x0:x1].astype(np.float32), mask=M[y0:y1, x0:x1].astype(np.float32), org=np.array([y0, x0]), occ=O[y0:y1, x0:x1], tone=tone)
    print('EARPAINT26 solve', TAG, 'ear verts', len(ev), 'texels', int((M > 0.5).sum()), 'tone BGR', tone.round(1), 'occ texel p50/p90/max', np.percentile(O[cv_ & (Wm > 0.5)], [50, 90, 100]).round(2), 'box', (y0, x0, y1 - y0, x1 - x0), '->', GP, flush=True)
    cv2.imwrite(f'{W15}/tmp/r26_ear/patch_{TAG}.png', np.hstack([Pd[y0:y1, x0:x1], cur[y0:y1, x0:x1], np.dstack([M[y0:y1, x0:x1] * 255] * 3)]).clip(0, 255).astype(np.uint8))
else:   # gain: global + very-low-frequency drawn / render gain, image space -> texels -> patch
    st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); g = dict(np.load(GP)); y0, x0 = g['org']; h, w = g['mask'].shape
    Pt = T(texel(V)[covt]); Nt = torch.nn.functional.normalize(T(texel(N)[covt]), dim=-1); Vt = T(V); tt = T(tri, torch.int32) if False else torch.tensor(tri, dtype=torch.int32, device=DEV)
    RR = '/home/jade/Documents/vibesong/assets/concepts/jade_turn_r2'; SIG = fa('sig', 5.0); num = {k: torch.zeros(len(Pt), 3, device=DEV) for k in 'PF'}; den = {k: torch.zeros(len(Pt), device=DEV) for k in 'PF'}; dbg = []
    for v in A_.get('views', 'head_front,head_q34_l,head_q34_r,head_profile_l,head_profile_r').split(','):
        p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]); R = 2048
        clip, pix, _ = project(Vt.float(), cam, 1024); c_ = clip.clone(); c_[:, 1] = -c_[:, 1]; rast, _ = dr.rasterize(ctx(), c_[None], tt, (R, R)); zb, _ = dr.interpolate(clip[:, 2:3].contiguous()[None], rast, tt); zb = torch.where(rast[0, ..., 3] > 0, zb[0, ..., 0], torch.full_like(zb[0, ..., 0], 9.0))
        cp, pp, _ = project(Pt.float(), cam, 1024); xi = (pp[:, 0] * R / 1024).long().clamp(0, R - 1); yi = (pp[:, 1] * R / 1024).long().clamp(0, R - 1)
        zn = torch.stack([zb[(yi + dy).clamp(0, R - 1), (xi + dx).clamp(0, R - 1)] for dy in (-1, 0, 1) for dx in (-1, 0, 1)]); vis = ((cp[:, 2][None] - zn).abs().min(0).values < 0.004 * float((clip[:, 2].max() - clip[:, 2].min())))
        ref = cv2.imread(f'{RR}/{v}.png').astype(np.float32); ren = cv2.imread(f'{W15}/metric/out/{TAG}/{v}.png')[..., :3].astype(np.float32)
        if ref.shape[0] != 1024: ref = cv2.resize(ref, (1024, 1024), interpolation=cv2.INTER_AREA)
        sk = np.load(f'{W15}/metric/ref/{v}_masks.npz')['skin'].astype(np.uint8); ok_ref = (cv2.erode(sk, np.ones((3, 3), np.uint8)) * (ref.sum(2) > 200)).astype(np.float32); ok_ren = cv2.erode(((ren.sum(2) > 200) & (ren[..., 2] > ren[..., 0] * 1.15)).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32)
        lp = lambda im, m: cv2.GaussianBlur(im * m[..., None], (0, 0), SIG) / np.maximum(cv2.GaussianBlur(m, (0, 0), SIG), 1e-3)[..., None]
        gimg = (lp(ref, ok_ref) + 2.0) / (lp(ren, ok_ren) + 2.0); conf = np.clip((np.minimum(cv2.GaussianBlur(ok_ref, (0, 0), SIG), cv2.GaussianBlur(ok_ren, (0, 0), SIG)) - 0.35) / 0.4, 0, 1)
        gt = torch.nn.functional.grid_sample(T(np.dstack([gimg, conf]).astype(np.float32)).permute(2, 0, 1)[None], (pp / 1024 * 2 - 1)[None, None].float(), align_corners=False)[0, :, 0].T
        sgn = 1.0 if float((Nt @ B[2].float()).mean()) != 0 else 1.0; fc = (Nt @ B[2].float()); wv_ = vis.float() * fc.clamp(min=0) ** 1.5 * gt[:, 3]; kk = 'P' if 'profile' in v else 'F'; num[kk] += wv_[:, None] * torch.log(gt[:, :3].clamp(min=0.05)); den[kk] += wv_; dbg.append((v[5:], int((wv_ > 0.05).sum())))
    def field(kk): return (num[kk] / den[kk].clamp(min=1e-6)[:, None]).cpu().numpy(), (den[kk] / 0.5).clamp(0, 1).cpu().numpy()
    def touv(val, cf):
        G = np.zeros((H, Wd) + val.shape[1:], np.float32); M = np.zeros((H, Wd), np.float32); G[covt] = val; M[covt] = cf; return np.flipud(G).copy(), np.flipud(M).copy()
    def blur(G, M, sg): return cv2.GaussianBlur(G * M[..., None], (0, 0), sg) / np.maximum(cv2.GaussianBlur(M, (0, 0), sg), 1e-3)[..., None]
    # albedo: PROFILE views (the neck_* shadow term is gated off there): global + very-low-frequency gain
    lgP, cfP = field('P'); glob = (lgP * cfP[:, None]).sum(0) / max(cfP.sum(), 1e-6); G, M = touv(lgP - glob, cfP); wb = fa('wide', 14.0)
    low = np.clip((blur(G, M, wb) @ np.array([0.11, 0.59, 0.30], np.float32))[..., None] * fa('lf', 0.7), np.log(fa('lo', 0.85)), np.log(fa('hi', 1.18))) * np.ones((1, 1, 3), np.float32);   # luminance only: per-channel low-frequency gains at the clamp gave olive / grey patches (te4)
    low = low * np.clip(cv2.GaussianBlur(M, (0, 0), wb) / 0.15, 0, 1)[..., None]; alb = np.clip(glob, -0.3, 0.3)[None, None] * fa('gl', 1.0) + low
    gain = np.exp(alb[y0:y0 + h, x0:x0 + w]); g['rgb'] = (g['rgb'] * gain).astype(np.float32)
    # front / 3/4 views: what the drawings still want darker after the albedo gain goes into the view-gated shadow mask (texture alpha = 1 - mask, paint_skin neck_* term, look rgb NRGB)
    lgF, cfF = field('F'); GF, MF = touv(lgF, cfF); mb = fa('mb', 3.0); lk = __import__('json').load(open(f'{W15}/build/{TAG}_look.json'))['paint']; nrgb = np.array([lk['neck_b'], lk['neck_g'], lk['neck_r']], np.float32) * lk.get('neck_amount', 1.0)
    res = blur(GF, MF, mb) - alb; seenF = np.clip(cv2.GaussianBlur(MF, (0, 0), mb) / 0.3, 0, 1); rl = res @ np.array([0.11, 0.59, 0.30], np.float32)
    lt = np.clip(rl, 0, 0.4) * seenF * fa('env', 0.0)   # env=1: where the FRONT drawings want the ear lighter than the profile-led albedo, the albedo takes the lighter envelope (the profile then needs its own gated darkening: lead's pjtone26 with ears included)
    g['rgb'] = (g['rgb'] * np.exp(lt[y0:y0 + h, x0:x0 + w, None])).astype(np.float32); dark = -(rl - lt) / float(nrgb @ np.array([0.11, 0.59, 0.30], np.float32))
    wide = cv2.GaussianBlur(dark * MF, (0, 0), 20) / np.maximum(cv2.GaussianBlur(MF, (0, 0), 20), 1e-3); nm = np.clip((seenF * dark + (1 - seenF) * wide * fa('unseen', 0.6)) * fa('ma', 1.0), 0 if 'alpha' not in g else -0.5, fa('mcap', 0.9))[y0:y0 + h, x0:x0 + w]
    g['alpha'] = np.clip(g['alpha'] if 'alpha' in g else np.zeros((h, w), np.float32), 0, 1) + nm.astype(np.float32); g['alpha'] = np.clip(g['alpha'], 0, fa('mcap', 0.9)); np.savez(GP, **g); mk = g['mask'] > 0.5
    print('EARPAINT26 shadow mask p50/p90/max', np.percentile(g['alpha'][mk], [50, 90, 100]).round(2), flush=True)
    print('EARPAINT26 gain', TAG, dbg, 'global gain BGR', np.exp(glob).round(3), 'low-frequency gain p5/95', np.exp(np.percentile(low[y0:y0 + h, x0:x0 + w][mk], [5, 95])).round(3), '->', GP, flush=True)
