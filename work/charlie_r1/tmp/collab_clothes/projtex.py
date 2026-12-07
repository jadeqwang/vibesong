"""Project the drawing (body_turn.png) onto a garment's UV texture through the solved body cameras (xcc, CPU).
usage: projtex.py GARMENTS.npz NAME CLASS OUT.png [RES] [--others name,name] [--flat]
- texel -> rest 3D (barycentric) -> posed per panel (garment skin weights, solved pose) -> drawing pixel
- visible only if nearest to the camera (z-buffer of Body + all garments, dense splats) AND the drawing pixel is of CLASS
- weight = facing^2 * panel weight (front/back 1, 3/4 .8, profile .6)
- de-light: divide by the drawing's large-scale (sigma 20 px) luminance of that class, rescaled to the class median, so seams,
  pockets and heather stay and the drawn shading does not double with the engine's light
- unpainted texels: diffusion fill (cv2.inpaint) inside UV islands, padded 8 px outside"""
import sys, json, numpy as np, cv2
import glbpose as g
from camlib import cam_axes, TGT

G = np.load(sys.argv[1]); name = sys.argv[2]; CLS = int(sys.argv[3]); out = sys.argv[4]
RES = int(sys.argv[5]) if len(sys.argv) > 5 and sys.argv[5].isdigit() else 2048
others = []
if '--others' in sys.argv: others = sys.argv[sys.argv.index('--others')+1].split(',')
FLAT = '--flat' in sys.argv
HP = float(sys.argv[sys.argv.index('--hp')+1]) if '--hp' in sys.argv else 0   # high-pass sigma (px): flat class colour x fine detail only
ref = cv2.imread('../../../../assets/concepts/charlie_turn_r1/body_turn.png')[:, :, ::-1].astype(np.float32)/255
seg = np.load('seg_body_turn.npz')['cls']
cam = json.load(open(__import__('os').environ.get('XCC_CAM', 'xcc_cam2.json')))
D = g.load('../../build/p29x1.glb', meshes=['Body'])
V = G[name+'/V']; F = G[name+'/F']; FT = G[name+'/FT']; VT = G[name+'/VT']; Wd = G[name+'/Wdense']
Wn = Wd/np.maximum(Wd.sum(1, keepdims=True), 1e-9)


def vnormals(V, F):
    n = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); N = np.zeros_like(V)
    for k in range(3): np.add.at(N, F[:, k], n)
    return N/np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)


N = vnormals(V, F)
# texel rasterisation in UV space
uvp = np.c_[VT[:, 0]*RES, (1-VT[:, 1])*RES]
tid = -np.ones((RES, RES), np.int32); bary = np.zeros((RES, RES, 3), np.float32)
for t in range(len(F)):
    P = uvp[FT[t]]
    x0, y0 = np.floor(P.min(0)).astype(int); x1, y1 = np.ceil(P.max(0)).astype(int)
    x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, RES-1), min(y1, RES-1)
    if x1 < x0 or y1 < y0: continue
    xs, ys = np.meshgrid(np.arange(x0, x1+1)+.5, np.arange(y0, y1+1)+.5)
    T = np.array([[P[0, 0]-P[2, 0], P[1, 0]-P[2, 0]], [P[0, 1]-P[2, 1], P[1, 1]-P[2, 1]]])
    if abs(np.linalg.det(T)) < 1e-9: continue
    Ti = np.linalg.inv(T)
    l = np.einsum('ij,jhw->ihw', Ti, np.stack([xs-P[2, 0], ys-P[2, 1]]))
    b = np.stack([l[0], l[1], 1-l[0]-l[1]], -1)
    m = (b >= -1e-4).all(-1)
    yy, xx = np.nonzero(m)
    tid[yy+y0, xx+x0] = t; bary[yy+y0, xx+x0] = b[yy, xx]
ty, tx = np.nonzero(tid >= 0); tt = tid[ty, tx]; bb = bary[ty, tx]
Fi = F[tt]
P3 = np.einsum('nk,nkj->nj', bb, V[Fi]); N3 = np.einsum('nk,nkj->nj', bb, N[Fi])
W3 = np.einsum('nk,nkj->nj', bb, Wn[Fi])
N3 /= np.maximum(np.linalg.norm(N3, axis=1, keepdims=True), 1e-9)
print('texels', len(P3), flush=True)


def dense(Vp, F, spx):
    """dense surface samples so that splats are gap-free at spx pixels per metre"""
    E = np.max(np.linalg.norm(Vp[F]-np.roll(Vp[F], 1, 1), axis=2), 1)*spx
    pts = [Vp]
    for n in (2, 3, 5, 8):
        sel = (E > n-1.5) if n < 8 else (E > 6.5)
        if not sel.any(): continue
        a = np.linspace(0, 1, n+1)
        A, B = np.meshgrid(a, a); m = A+B <= 1
        A, B = A[m], B[m]
        Q = Vp[F[sel]]
        pts.append((Q[:, None, 0]*A[None, :, None] + Q[:, None, 1]*B[None, :, None] + Q[:, None, 2]*(1-A-B)[None, :, None]).reshape(-1, 3))
    return np.vstack(pts)


acc = np.zeros((len(P3), 3)); wacc = np.zeros(len(P3))
pw = {0: 1.0, 1: .8, 2: .6, 3: 1.0}
for r in cam:
    pose = r['shot']['pose']; Sm = g.bone_mats(D, pose)
    xa, ya = cam_axes(r['yaw'], r['pitch'], r['roll']); za = np.cross(xa, ya)   # towards camera
    s = r['px_per_m']; cx, cy = r['cx'], r['cy']
    H, Wimg = seg.shape

    def skin(Vr, Wr):
        M = np.einsum('nj,jab->nab', Wr, Sm)
        return np.einsum('nab,nb->na', M, np.c_[Vr, np.ones(len(Vr))])[:, :3], M

    def proj(P):
        d = P - TGT
        return cx + s*(d @ xa), cy - s*(d @ ya), d @ za
    # z-buffer: body + this garment + others
    occ = [x for x in g.posed(D, pose)]
    zb = np.full((H, Wimg), -1e9, np.float32)
    srcs = [(Vp, Fb) for (_, _, Vp, Fb) in occ]
    for nm in [name]+others:
        Wo = G[nm+'/Wdense']; Wo = Wo/np.maximum(Wo.sum(1, keepdims=True), 1e-9)
        Vo, _ = skin(G[nm+'/V'], Wo); srcs.append((Vo, G[nm+'/F']))
    for Vp, Fb in srcs:
        Q = dense(Vp, Fb, s)
        u, v, z = proj(Q); ui, vi = np.round(u).astype(int), np.round(v).astype(int)
        ok = (ui >= 0) & (ui < Wimg) & (vi >= 0) & (vi < H)
        np.maximum.at(zb, (vi[ok], ui[ok]), z[ok].astype(np.float32))
    Pp, M = skin(P3, W3)
    Np = np.einsum('nab,nb->na', M[:, :3, :3], N3); Np /= np.maximum(np.linalg.norm(Np, axis=1, keepdims=True), 1e-9)
    u, v, z = proj(Pp)
    ui, vi = np.round(u).astype(int), np.round(v).astype(int)
    ok = (ui >= 0) & (ui < Wimg) & (vi >= 0) & (vi < H)
    vis = np.zeros(len(P3), bool)
    vis[ok] = (z[ok] >= zb[vi[ok], ui[ok]] - 0.006) & (seg[vi[ok], ui[ok]] == CLS)
    # keep away from class borders (2 px) to avoid sampling skin/background fringe
    inner = cv2.erode((seg == CLS).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    vis[ok] &= inner[vi[ok], ui[ok]]
    facing = np.clip(Np @ za, 0, 1)
    w = facing**2*pw[r['panel']]*vis
    # de-lit drawing colour for this class
    msk = (seg == CLS).astype(np.float32)
    lum = ref.mean(2)
    bl = cv2.GaussianBlur(lum*msk, (0, 0), 20)/np.maximum(cv2.GaussianBlur(msk, (0, 0), 20), 1e-3)
    tgt = np.median(lum[seg == CLS])
    col = ref if FLAT else ref*(tgt/np.maximum(bl, 1e-3))[..., None]
    if HP > 0:
        base = np.median(ref[seg == CLS], 0)
        bs = cv2.GaussianBlur(lum*msk, (0, 0), HP)/np.maximum(cv2.GaussianBlur(msk, (0, 0), HP), 1e-3)
        detail = np.clip((lum - bs)/np.maximum(bs, 1e-3), -0.6, 0.6)
        col = base[None, None, :]*(1 + 1.0*detail)[..., None]
    # bilinear sample
    sel = np.where(w > 0)[0]
    from scipy.ndimage import map_coordinates
    c = np.stack([map_coordinates(col[..., k], [v[sel], u[sel]], order=1) for k in range(3)], 1)
    acc[sel] += c*w[sel, None]; wacc[sel] += w[sel]
    print('panel', r['panel'], 'visible texels', int((w > 0).sum()), flush=True)
tex = np.zeros((RES, RES, 3), np.float32); have = np.zeros((RES, RES), np.uint8)
good = wacc > 0.02
tex[ty[good], tx[good]] = acc[good]/wacc[good, None]; have[ty[good], tx[good]] = 1
island = (tid >= 0).astype(np.uint8)
print('coverage of islands', round(float(good.mean()), 3))
t8 = np.clip(tex*255, 0, 255).astype(np.uint8)[:, :, ::-1]
hole = ((island > 0) & (have == 0)).astype(np.uint8)
pad = cv2.dilate(island, np.ones((17, 17), np.uint8))
fillmask = ((pad > 0) & (have == 0)).astype(np.uint8)
t8 = cv2.inpaint(t8, fillmask, 6, cv2.INPAINT_TELEA)
if HP > 0:   # give inpainted texels the same fine grain as the painted ones (no smooth patches)
    det = (t8.astype(np.float32) - cv2.GaussianBlur(t8.astype(np.float32), (0, 0), 3))
    sd = det[have > 0].std(0) if (have > 0).any() else np.zeros(3)
    nz = np.random.default_rng(0).normal(0, 1, t8.shape[:2]).astype(np.float32)
    nz = cv2.GaussianBlur(nz, (0, 0), 0.8); nz /= nz.std()
    f = (fillmask > 0)
    t8 = np.where(f[..., None], np.clip(t8 + nz[..., None]*sd.mean(), 0, 255), t8).astype(np.uint8)
cv2.imwrite(out, t8)
np.save(out.replace('.png', '_have.npy'), have)
