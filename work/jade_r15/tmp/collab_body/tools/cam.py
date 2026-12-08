# full-body cameras of the r38 sheet (work/jade_r15/tmp/fullbody_r38/align.json): Godot ortho render 1536x2304, size 2.0 m, target (0,.84,0)
# -> drawing px = s * render px + t.  project(Pg, view) for Godot-frame points; raster(Pg, F, view) = drawing-space mask (full drawing size).
import json, numpy as np, cv2
FB = '/home/jade/Documents/vibesong/work/jade_r15/tmp/fullbody_r38'
DRAW = '/home/jade/Documents/vibesong/assets/concepts/jade_turn_r2/body_turn.png'
A = json.load(open(f'{FB}/align.json'))
YAW = dict(front=0.0, q34=22.0, profile=90.0, back=180.0)
PANEL = dict(front=(0, 384), q34=(384, 768), profile=(768, 1152), back=(1152, 1536))
RES = (1536, 2304); ORTHO = 2.0; TGT = np.array([0, 0.84, 0])
def shots(names=('front', 'q34', 'profile', 'back'), res=RES, extra=None):
    out = []
    for v in names:
        s = dict(name=v, yaw=YAW[v], pitch=0, target=TGT.tolist(), res=list(res), ortho=ORTHO * res[1] / RES[1] * RES[1] / res[1])
        s['ortho'] = ORTHO
        if extra: s.update(extra)
        out.append(s)
    return out
def basis(yaw):
    y = np.radians(yaw); back = np.array([np.sin(y), 0, np.cos(y)]); up = np.array([0, 1.0, 0]); right = np.cross(up, back); right /= np.linalg.norm(right)
    return right, np.cross(back, right), back
def to_render(Pg, view):
    r, u, b = basis(YAW[view]); q = Pg - TGT; ppm = RES[1] / ORTHO
    return np.c_[RES[0] / 2 + (q @ r) * ppm, RES[1] / 2 - (q @ u) * ppm], q @ b
def project(Pg, view):
    a = A[view]; s = a['scale_render_to_drawing']; t = np.array(a['t'])
    rp, depth = to_render(Pg, view); return rp * s + t, depth
def drawing():
    return cv2.imread(DRAW)
def fgmask(im, thr=18):
    bg = np.median(np.concatenate([im[:8].reshape(-1, 3), im[-8:].reshape(-1, 3)]), 0)
    return (np.abs(im.astype(int) - bg).max(2) > thr).astype(np.uint8)
def raster(Pg, F, view, shape=(1024, 1536), ss=4):
    """silhouette mask in drawing px (supersampled ss x)"""
    p, _ = project(Pg, view); p = np.round(p * ss).astype(np.int32)
    m = np.zeros((shape[0] * ss, shape[1] * ss), np.uint8)
    for t in p[F]: cv2.fillConvexPoly(m, t, 1)
    return cv2.resize(m.astype(np.float32), (shape[1], shape[0]), interpolation=cv2.INTER_AREA) > 0.5
def mm_per_px(view): return A[view]['mm_per_drawing_px']
def y_of_row(row, view):
    """world height (Godot y) of a drawing row"""
    a = A[view]; s = a['scale_render_to_drawing']; ty = a['t'][1]; ppm = RES[1] / ORTHO
    return TGT[1] + (RES[1] / 2 - (row - ty) / s) / ppm
def shade(parts, view, shape=(1024, 1536), ss=2, base=None):
    """painter's-algorithm Lambert preview in drawing px. parts = [(Pg, F, bgr)], Godot coords. returns image (drawing size)"""
    im = (cv2.resize(base, (shape[1] * ss, shape[0] * ss)) if base is not None else np.full((shape[0] * ss, shape[1] * ss, 3), 215, np.uint8)).copy()
    r, u, b = basis(YAW[view]); L = 0.5 * b + 0.6 * u + 0.3 * r; L /= np.linalg.norm(L)
    allt = []
    for Pg, F, col in parts:
        p, dep = project(Pg, view); T = Pg[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        lam = np.clip(np.abs(n @ L), 0, 1) * 0.75 + 0.25; d = dep[F].mean(1)
        for k in range(len(F)): allt.append((d[k], p[F[k]] * ss, np.array(col) * lam[k]))
    allt.sort(key=lambda t: t[0])
    for d, pp, c in allt: cv2.fillConvexPoly(im, np.round(pp).astype(np.int32), tuple(int(x) for x in c))
    return cv2.resize(im, (shape[1], shape[0]), interpolation=cv2.INTER_AREA)
def zbuffer(parts, view, shape=(1024, 1536), ss=2, chunk=20000):
    """true depth-buffer raster (numpy). parts = [(Pg, F)] Godot coords. returns (part id map -1 = none, tri id map, depth) at ss x drawing px"""
    H, W = shape[0] * ss, shape[1] * ss; Z = np.full(H * W, np.inf); PID = np.full(H * W, -1, np.int32); TID = np.full(H * W, -1, np.int64)
    for pi, (Pg, F) in enumerate(parts):
        p, dep = project(Pg, view); p = p * ss - 0.5; T = p[F]; D = dep[F]          # camera looks along -back: smaller depth = nearer? see below
        D = -D                                                                             # depth along view direction (larger q@back = nearer cam)
        lo = np.floor(T.min(1)).astype(int); hi = np.ceil(T.max(1)).astype(int); ext = (hi - lo).max(1)
        for k in np.unique(np.clip(2 ** np.ceil(np.log2(np.maximum(ext, 1))), 1, 512).astype(int)):
            sel = np.flatnonzero(np.clip(2 ** np.ceil(np.log2(np.maximum(ext, 1))), 1, 512).astype(int) == k)
            g = np.arange(k + 1); gx, gy = np.meshgrid(g, g); gx = gx.ravel(); gy = gy.ravel()
            step = max(1, chunk // len(gx))
            for c0 in range(0, len(sel), step):
                s = sel[c0:c0 + step]; t = T[s]; X = lo[s, 0:1] + gx[None]; Y = lo[s, 1:2] + gy[None]
                a, b, c = t[:, 0], t[:, 1], t[:, 2]
                den = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1]); den = np.where(np.abs(den) < 1e-12, 1e-12, den)
                w0 = ((b[:, 1:2] - c[:, 1:2]) * (X - c[:, 0:1]) + (c[:, 0:1] - b[:, 0:1]) * (Y - c[:, 1:2])) / den[:, None]
                w1 = ((c[:, 1:2] - a[:, 1:2]) * (X - c[:, 0:1]) + (a[:, 0:1] - c[:, 0:1]) * (Y - c[:, 1:2])) / den[:, None]
                w2 = 1 - w0 - w1; ins = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6) & (X >= 0) & (X < W) & (Y >= 0) & (Y < H)
                z = w0 * D[s, 0:1] + w1 * D[s, 1:2] + w2 * D[s, 2:3]
                if not ins.any(): continue
                pix = (Y * W + X)[ins]; zz = z[ins]; tt = np.broadcast_to(s[:, None], X.shape)[ins]
                o = np.lexsort((zz, pix)); pix, zz, tt = pix[o], zz[o], tt[o]; f = np.r_[True, pix[1:] != pix[:-1]]
                pix, zz, tt = pix[f], zz[f], tt[f]; better = zz < Z[pix]
                Z[pix[better]] = zz[better]; PID[pix[better]] = pi; TID[pix[better]] = tt[better]
    return PID.reshape(H, W), TID.reshape(H, W), Z.reshape(H, W)
