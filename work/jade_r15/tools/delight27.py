# delight27.py : r24 tone fork. OPTION B for the profile tone: the drawn front / 3/4 jaw shadow is REMOVED from the albedo (de-lit) instead of being hidden by the profile-gated pj term.
#   .venv/bin/python tools/delight27.py bake TAG FILE.npz [amt=1 r=6 cap=0.45]
#       texture step (after nfill25, BEFORE iriswarp23 / neckalpha21; alpha kept): build/TAG_tex_final.png *= exp(-amt * d * rgb) in linear light, d = the frozen signed profile field
#       (pjtone26 solve file: pos, d, rgb; solved on a build WITHOUT any tone term) interpolated to every texel of the spherical skin island by position (radius r mm).
#       Backup build/TAG_tex_final_predelight27.png (a present backup is the start state: repeatable).
#   .venv/bin/python tools/delight27.py comp TAG [out=build/delight27_comp_TAG.npz sig=7 cap=0.45 nz0=0.35 nz1=0.85]
#       TAG = a scored build carrying the bake and NO pj term. Solves the compensation for the front / 3/4 views as a VIEW-NORMAL (grazing) term, the same at every yaw:
#       shader pj_mode 1: c *= exp(-(mask - .5) * 2 * pj_rgb * (1 - smoothstep(pj_nz0, pj_nz1, n_view.z))). Per vertex m = sum_v L_v g_v / (sum_v g_v^2 + eps), L_v = low-pass
#       log(render / drawing) at the vertex in view v (front, q34_l, q34_r), g_v the grazing gate there. Output = a pjtone26-format file: apply with
#       blender -b build/TAG.blend -P tools/pjtone26.py -- apply TAG FILE  then  python3 tools/delight27.py look TAG nz0 nz1  (sets pj_mode 1).
import sys, os, json
R_ = '/home/jade/Documents/vibesong/work/jade_r15'; sys.path.insert(0, R_ + '/tools')
mode = sys.argv[1]; TAG = sys.argv[2]; Q = dict(a.split('=') for a in sys.argv[3:] if '=' in a); fa = lambda k, d: float(Q.get(k, d))
if mode == 'look':
    lp_ = f'{R_}/build/{TAG}_look.json'; lk = json.load(open(lp_)); lk['paint'].update(pj_mode=1.0, pj_nz0=float(sys.argv[3]), pj_nz1=float(sys.argv[4])); json.dump(lk, open(lp_, 'w'), indent=1); print('DELIGHT27 look', TAG, 'pj_mode 1'); sys.exit()
if mode == 'bake':
    import numpy as _np, cv2 as _cv
    FILE = sys.argv[3]; _pt = f'{R_}/build/{TAG}_tex_final.png'; _bk = _pt.replace('.png', '_predelight27.png')
    if os.path.exists(_bk): _cv.imwrite(_pt, _cv.imread(_bk, _cv.IMREAD_UNCHANGED))
    else: _cv.imwrite(_bk, _cv.imread(_pt, _cv.IMREAD_UNCHANGED))
    import nfill25_common as common; _av = list(sys.argv); common.setup(TAG, globals()); Q = dict(a.split('=') for a in _av[4:] if '=' in a); fa = lambda k, d: float(Q.get(k, d))   # setup() overwrites Q / f in globals
    from scipy.spatial import cKDTree
    D = np.load(FILE); pos, d, rgb = D['pos'].astype(np.float64), D['d'].astype(np.float64), D['rgb'].astype(np.float64)
    raw = cv2.imread(pt, cv2.IMREAD_UNCHANGED); tex = raw[..., :3][..., ::-1].astype(np.float64) / 255.0; H_, W_ = tex.shape[:2]
    m = (cf > 0) & (Pi[..., 1] > pos[:, 1].min() - 0.01) & (Pi[..., 1] < pos[:, 1].max() + 0.01); P = Pi[m].astype(np.float64); r = fa('r', 6) * 1e-3
    dist, idx = cKDTree(pos).query(P, k=4, distance_upper_bound=r * 1.0001, workers=8); ok = np.isfinite(dist); ww = np.where(ok, np.maximum(1 - dist / r, 0) ** 2, 0); dd = np.where(ok, d[np.minimum(idx, len(d) - 1)], 0)
    dt = (ww * dd).sum(1) / np.maximum(ww.sum(1), 1e-9) * np.minimum(1.0, ww.max(1) * 4); dmap = np.zeros((H_, W_)); dmap[m] = dt
    sst = lambda a_, b_, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a_) / (b_ - a_), 0, 1))
    # JAW ZONE only (the field file covers the whole side of the face up to the eye line and is noisy: baked whole it blotches the front cheeks): texels below ytop that turn away
    # from the front camera (side of the jaw, lower cheek side, under-jaw, neck side); the field is low-passed (normalised blur, sig texels) so only the band survives
    wz = (sst(fa('ytop', 1.445), fa('ytop', 1.445) - 0.02, Pi[..., 1]) * (1 - sst(fa('f0', 0.35), fa('f1', 0.75), Ni[..., 2])) * (cf > 0)).astype(np.float32)
    sg = fa('blur', 30); mm = m.astype(np.float32); dmap = cv2.GaussianBlur((dmap * mm).astype(np.float32), (0, 0), sg) / (cv2.GaussianBlur(mm, (0, 0), sg) + 1e-4)
    dmap = dmap * cv2.GaussianBlur(wz, (0, 0), 6) * (cf > 0) * fa('amt', 1.0); cv2.imwrite(f'{R_}/tmp/r27_tone/wz_{TAG}.png', (wz * 255).astype(np.uint8)[::4, ::4])
    out = (np.clip(tex, 0, 1) ** 2.2 * np.exp(-dmap[..., None] * rgb * 0.5 / 0.5)) ** (1 / 2.2)   # pjtone26 apply writes pj_rgb = rgb * DMAX with mask = d / DMAX: the product is d * rgb
    raw[..., :3] = np.clip(out[..., ::-1] * 255.0 + 0.5, 0, 255).astype(np.uint8); cv2.imwrite(pt, raw); cv2.imwrite(f'{R_}/tmp/r27_tone/dmap_{TAG}.png', np.clip(127 + dmap * 280, 0, 255).astype(np.uint8)[::4, ::4])
    print(f'DELIGHT27 bake {TAG}: texels |d| > .03: {int((np.abs(dmap) > 0.03).sum())} of {int((cf > 0).sum())}, d min {dmap.min():+.2f} max {dmap.max():+.2f} file {os.path.basename(FILE)}'); sys.exit()
if mode == 'comp':
    from fitlib import *
    import nvdiffrast.torch as dr, scipy.sparse as sp
    out = Q.get('out', f'{R_}/build/delight27_comp_{TAG}.npz'); st = dict(np.load(f'{R_}/build/{TAG}_fit.npz')); B_ = np.load(f'{R_}/build/{TAG}_base.npz', allow_pickle=True)
    V = B_['Body/V'].astype(np.float64); tri = B_['Body/tri'].astype(np.int64); ears = B_['Body/w_ears'] > 0.3; lips = B_['Body/w_lips'] > 0.3
    fn = np.cross(V[tri[:, 1]] - V[tri[:, 0]], V[tri[:, 2]] - V[tri[:, 0]]); N = np.zeros_like(V)
    for k in range(3): np.add.at(N, tri[:, k], fn)
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    sst = lambda a_, b_, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a_) / (b_ - a_), 0, 1))
    zone = sst(fa('ytop', 1.445), fa('ytop', 1.445) - 0.02, V[:, 1]) * sst(1.30, 1.325, V[:, 1]) * sst(-0.075, -0.045, V[:, 2]) * ~ears * ~lips * (1 - sst(fa('f0', 0.3), fa('f1', 0.7), N[:, 2]))   # side-turned skin only (same gate as the bake): front-of-face vertices are grazing in PROFILE and a mask there puts a pale wedge beside the nose in the side view (ua5)
    lin = lambda im: (im[..., ::-1].astype(np.float32) / 255.0) ** 2.2; sig = fa('sig', 7); nz0, nz1 = fa('nz0', 0.35), fa('nz1', 0.85)
    def lp(im, m): return cv2.GaussianBlur(im * m[..., None], (0, 0), sig) / (cv2.GaussianBlur(m, (0, 0), sig)[..., None] + 1e-6)
    num = np.zeros((len(V), 3)); den = np.zeros(len(V)); tt = torch.tensor(tri, dtype=torch.int32, device='cuda')
    for v, wv in (('head_front', 1.0), ('head_q34_l', 1.0), ('head_q34_r', 1.0)):
        t = target(v); D = lin(t['raw']); Rb = cv2.imread(f'{R_}/metric/out/{TAG}/{v}.png')[..., :3]; R = lin(Rb); Rb = Rb.astype(int)
        p = T(st['cam_' + v]); Bc = cam_basis(p[0], p[1], p[2]); tg = T(st['camt_' + v]) + p[4] * Bc[0] + p[5] * Bc[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tg)
        clip, pix, _ = project(T(V), cam, 1024); c = clip.clone(); c[:, 1] = -c[:, 1]; rast, _ = dr.rasterize(ctx(), c[None], tt, (1024, 1024)); tid = rast[0, ..., 3].long().cpu().numpy() - 1; pix = pix.cpu().numpy()
        Bn = Bc.cpu().numpy(); q = pix.round().astype(int).clip(0, 1023); vis = np.zeros(len(V), bool)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                h = tid[(q[:, 1] + dy).clip(0, 1023), (q[:, 0] + dx).clip(0, 1023)]; vis |= (h >= 0) & (tri[np.clip(h, 0, len(tri) - 1)] == np.arange(len(V))[:, None]).any(1)
        sgn = np.sign((N[vis] @ Bn[2]).mean()); facing = (N @ Bn[2]) * sgn; g = 1 - sst(nz0, nz1, facing)
        hsv = cv2.cvtColor(Rb.astype(np.uint8), cv2.COLOR_BGR2HSV); rskin = (Rb[..., 2] > Rb[..., 1] + 12) & (Rb[..., 1] > Rb[..., 0] + 6) & (hsv[..., 2] > 70) & (tid >= 0)
        m = cv2.erode((rskin & t['face']).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32); L = np.log((lp(R, m) + 1e-4) / (lp(D, m) + 1e-4)); ok = cv2.GaussianBlur(m, (0, 0), sig) > 0.3
        s = vis & (facing > 0.05) & (zone > 0.02) & ok[q[:, 1], q[:, 0]]; num[s] += wv * L[q[s, 1], q[s, 0]] * g[s, None]; den[s] += wv * g[s] ** 2
        print(f'DELIGHT27 comp {v[5:]}: zone verts seen {int(s.sum())}, of them grazing (g > .3) {int((s & (g > 0.3)).sum())} | mean log(render/drawing) on the grazing ones', np.round(L[q[s & (g > 0.3), 1], q[s & (g > 0.3), 0]].mean(0), 3), flush=True)
    seen = den > fa('gmin', 0.08); Lv = np.zeros((len(V), 3)); Lv[seen] = num[seen] / (den[seen][:, None] + fa('eps', 0.05))
    e = np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]); As = sp.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(V),) * 2).tocsr(); As = ((As + As.T) > 0).astype(np.float64); deg = np.maximum(np.asarray(As.sum(1)).ravel(), 1)
    X = Lv.copy(); zz = zone > 0.02
    for _ in range(200): X = np.where(seen[:, None], Lv, (As @ X) / deg[:, None]) * zz[:, None]
    lum = X @ np.array([0.3, 0.6, 0.1]); cap = fa('cap', 0.45); d = np.clip(lum, -cap, cap) * zone
    for _ in range(int(fa('smooth', 6))): d = 0.5 * d + 0.5 * (As @ d) / deg
    w = zone > 0.5; rgb = np.clip((X[w] * lum[w, None]).sum(0) / max((lum[w] ** 2).sum(), 1e-9), 0.6, 1.5)
    if os.path.exists(f'{R_}/build/{TAG}_pjtone.npz') and 'fresh' not in sys.argv: O = np.load(f'{R_}/build/{TAG}_pjtone.npz'); d = np.clip(O['d'] + d * 0.8, -cap, cap); print('DELIGHT27 comp refine pass on top of', TAG)
    k = zone > 0.02; np.savez(out, pos=V[k].astype(np.float32), d=d[k].astype(np.float32), rgb=rgb, line=np.zeros(2), nz=np.array([nz0, nz1]))
    print(f'DELIGHT27 comp {TAG}: verts {int(k.sum())} seen {int((seen & k).sum())} | m p10 {np.percentile(d[w], 10):+.2f} p50 {np.median(d[w]):+.2f} p90 {np.percentile(d[w], 90):+.2f} | rgb {np.round(rgb, 3)} -> {out}')
