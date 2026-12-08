# projection bake of the drawing onto garment UVs: every texel's 3D point is projected into the 4 drawing views; used where it is
# visible (z-buffer of all parts), faces the camera, and the view's class mask says this garment is there. Weighted by facing^2.
import numpy as np, cv2
import cam
from jbglb import gl
VIEWS = ('front', 'q34', 'profile', 'back')
def raster2d(T, W, H, chunk=40000):
    """T (m,3,2) pixel coords -> (pix, tri, w (k,3)) for every pixel centre inside a triangle"""
    out_p, out_t, out_w = [], [], []
    lo = np.floor(T.min(1)).astype(int); hi = np.ceil(T.max(1)).astype(int); ext = (hi - lo).max(1)
    kk = np.clip(2 ** np.ceil(np.log2(np.maximum(ext, 1))), 1, 1024).astype(int)
    for k in np.unique(kk):
        sel = np.flatnonzero(kk == k); g = np.arange(k + 1); gx, gy = np.meshgrid(g, g); gx = gx.ravel(); gy = gy.ravel()
        step = max(1, chunk // len(gx))
        for c0 in range(0, len(sel), step):
            s = sel[c0:c0 + step]; t = T[s]; X = lo[s, 0:1] + gx[None]; Y = lo[s, 1:2] + gy[None]; xc = X + 0.5; yc = Y + 0.5
            a, b, c = t[:, 0], t[:, 1], t[:, 2]
            den = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1]); den = np.where(np.abs(den) < 1e-12, 1e-12, den)
            w0 = ((b[:, 1:2] - c[:, 1:2]) * (xc - c[:, 0:1]) + (c[:, 0:1] - b[:, 0:1]) * (yc - c[:, 1:2])) / den[:, None]
            w1 = ((c[:, 1:2] - a[:, 1:2]) * (xc - c[:, 0:1]) + (a[:, 0:1] - c[:, 0:1]) * (yc - c[:, 1:2])) / den[:, None]
            w2 = 1 - w0 - w1; ins = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6) & (X >= 0) & (X < W) & (Y >= 0) & (Y < H)
            if not ins.any(): continue
            out_p.append((Y * W + X)[ins]); out_t.append(np.broadcast_to(s[:, None], X.shape)[ins]); out_w.append(np.stack([w0[ins], w1[ins], w2[ins]], 1))
    return np.concatenate(out_p), np.concatenate(out_t), np.concatenate(out_w)
def pullpush(img, w):
    """fill texels with w==0 from coarser levels (keeps known texels)"""
    if min(img.shape[:2]) <= 2: 
        m = w.sum(); return np.broadcast_to((img * w[..., None]).sum((0, 1)) / max(m, 1e-9), img.shape).copy()
    H, W = img.shape[:2]; h2, w2 = (H + 1) // 2, (W + 1) // 2
    iw = img * w[..., None]; ws = cv2.resize(w, (w2, h2), interpolation=cv2.INTER_AREA); cs = cv2.resize(iw, (w2, h2), interpolation=cv2.INTER_AREA)
    c = np.where(ws[..., None] > 1e-6, cs / np.maximum(ws[..., None], 1e-6), 0); c = pullpush(c, (ws > 1e-6).astype(np.float32))
    up = cv2.resize(c, (W, H), interpolation=cv2.INTER_LINEAR); return np.where(w[..., None] > 0, img, up)
def bake(V, F, UV, gi, parts, masks, N=1024, zb=None, tol=0.006, minfacing=0.15, decals=(), sharp=6, post=None, paint3d=None):
    """V,F,UV: garment (Blender frame, UV per corner). parts: [(Pg,F)] all Godot-frame parts for occlusion (garment = index gi).
    masks: {view: bool drawing mask}. returns tex (N,N,3) uint8 (filled), weight map, zbuffers (for reuse)"""
    D = cam.drawing().astype(np.float32); T = UV.copy(); T[..., 1] = 1 - T[..., 1]; T = T * N
    pix, tri, w = raster2d(T, N, N)
    P = (V[F[tri]] * w[..., None]).sum(1); Pg = gl(P)
    Vg = gl(V); fn = np.cross(Vg[F[:, 1]] - Vg[F[:, 0]], Vg[F[:, 2]] - Vg[F[:, 0]]); fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12; n = fn[tri]
    acc = np.zeros((N * N, 3)); wt = np.zeros(N * N); zb = zb or {}
    for v in VIEWS:
        if v not in zb: zb[v] = cam.zbuffer(parts, v, ss=2)
        pid, tid, Z = zb[v]; p, dep = cam.project(Pg, v); q = np.round(p * 2 - 0.5).astype(int)
        H2, W2 = pid.shape; ok = (q[:, 0] >= 0) & (q[:, 0] < W2) & (q[:, 1] >= 0) & (q[:, 1] < H2)
        qx = np.clip(q[:, 0], 0, W2 - 1); qy = np.clip(q[:, 1], 0, H2 - 1)
        _, _, b = cam.basis(cam.YAW[v]); fac = np.abs(n @ b)                     # two-sided cloth
        vis = ok & (pid[qy, qx] == gi) & (np.abs(Z[qy, qx] - (-dep)) < tol) & (fac > minfacing)
        px = np.clip(np.round(p[:, 0]).astype(int), 0, D.shape[1] - 1); py = np.clip(np.round(p[:, 1]).astype(int), 0, D.shape[0] - 1)
        vis &= masks[v][py, px]
        ww = np.where(vis, fac ** sharp, 0); np.add.at(acc, pix, D[py, px] * ww[:, None]); np.add.at(wt, pix, ww)
    img = np.where(wt[:, None] > 0, acc / np.maximum(wt[:, None], 1e-9), 0).reshape(N, N, 3).astype(np.float32)
    cover = np.zeros(N * N, bool); cover[pix] = True
    filled = pullpush(img, (wt > 0).reshape(N, N).astype(np.float32))
    if post is not None:
        if paint3d is not None:
            lab = np.zeros(N * N, bool); lab[pix] = paint3d(P, tri); filled = post(filled, lab.reshape(N, N))
        else: filled = post(filled)
    filled = filled.reshape(-1, 3)
    for dc in decals:                                    # canonical decal images, projected from one view onto the visible texels
        v = dc['view']; pid, tid, Z = zb[v]; p, dep = cam.project(Pg, v); q = np.round(p * 2 - 0.5).astype(int)
        qx = np.clip(q[:, 0], 0, pid.shape[1] - 1); qy = np.clip(q[:, 1], 0, pid.shape[0] - 1); _, _, b = cam.basis(cam.YAW[v])
        vis = (pid[qy, qx] == gi) & (np.abs(Z[qy, qx] - (-dep)) < tol) & (np.abs(n @ b) > 0.2)
        im = cv2.imread(dc['img'], cv2.IMREAD_UNCHANGED).astype(np.float32); H, W = im.shape[:2]; d = dc['dot_d'] / dc['dot_frac']
        u = (p[:, 0] - dc['dot_c'][0]) / d + 0.5; w_ = (p[:, 1] - dc['dot_c'][1]) / (d * H / W) + dc['dot_cy_frac']
        inn = vis & (u >= 0) & (u < 1) & (w_ >= 0) & (w_ < 1)
        sx = (u[inn] * W).astype(int); sy = (w_[inn] * H).astype(int)
        # area-average the big source image down to ~texel size first (avoid aliasing)
        k = max(1, int(W / max(4, dc['dot_d'] * 4))); small = cv2.resize(im, (W // k, H // k), interpolation=cv2.INTER_AREA)
        c = small[np.clip(sy // k, 0, small.shape[0] - 1), np.clip(sx // k, 0, small.shape[1] - 1)]; a = c[:, 3:4] / 255.0
        tpx = pix[inn]; filled[tpx] = filled[tpx] * (1 - a) + c[:, :3] * a
    filled = filled.reshape(N, N, 3)
    return np.clip(filled, 0, 255).astype(np.uint8), wt.reshape(N, N), cover.reshape(N, N), zb
