# shared: mesh loading (Godot coords, y up), Godot-identical camera, nvdiffrast helpers
import numpy as np, torch, nvdiffrast.torch as dr, math
DEV = 'cuda'
_ctx = None
def ctx():
    global _ctx
    if _ctx is None: _ctx = dr.RasterizeCudaContext()
    return _ctx
def T(a, dt=torch.float32): return torch.as_tensor(np.asarray(a), dtype=dt, device=DEV)
def load(path):
    z = np.load(path, allow_pickle=False); D = {}
    for k in z.files:
        o, f = k.split('/'); D.setdefault(o, {})[f] = z[k]
    return D
def corner_mesh(d, V=None):
    """split to per-corner vertices: returns dict with pos (3T,3) index map vid (3T,), uv (3T,2), n (3T,3), tri (T,3), mat (T,)"""
    tri = d['tri']; tl = d['tri_loop']; nT = len(tri)
    vid = tri.reshape(-1)
    uv = d['loop_uv'][tl.reshape(-1)] if 'loop_uv' in d else np.zeros((nT * 3, 2))
    n = d['loop_n'][tl.reshape(-1)]
    return dict(vid=vid, uv=uv, n=n, tri=np.arange(nT * 3, dtype=np.int32).reshape(-1, 3), mat=d['tri_mat'])
def dir_(yaw, pitch):
    return torch.stack([torch.sin(yaw) * torch.cos(pitch), torch.sin(pitch), torch.cos(yaw) * torch.cos(pitch)])
def cam_basis(yaw, pitch, roll):
    """Godot look_at_from_position(t + dir*dist, t) then rotate_object_local(Z, roll). returns right, up, back (camera +Z, towards viewer) as rows of 3x3"""
    back = dir_(yaw, pitch)
    upw = torch.tensor([0., 1., 0.], device=back.device, dtype=back.dtype)
    right = torch.linalg.cross(upw, back); right = right / right.norm()
    up = torch.linalg.cross(back, right)
    c, s = torch.cos(roll), torch.sin(roll)
    r2 = c * right + s * up; u2 = -s * right + c * up
    return torch.stack([r2, u2, back])
def project(P, cam, res=1024):
    """cam: dict yaw,pitch,roll (rad tensors), size (ortho vertical size m), target (3,). optional 'fov' (rad) + 'dist' for perspective.
    returns clip-space (N,4) for nvdiffrast (y up), and pixel coords (N,2) (y down), depth (N,) (bigger = nearer camera)"""
    B = cam_basis(cam['yaw'], cam['pitch'], cam['roll'])
    q = (P - cam['target']) @ B.T   # x right, y up, z towards viewer
    if 'fov' in cam and cam['fov'] is not None:
        d = cam['dist']; zc = d - q[:, 2]
        f = 1.0 / torch.tan(cam['fov'] / 2)
        x = q[:, 0] * f / zc; y = q[:, 1] * f / zc
        w = torch.ones_like(x)
    else:
        h = cam['size'] / 2
        x = q[:, 0] / h; y = q[:, 1] / h
    z = -q[:, 2] / 2.0   # ndc z in [-1,1] for |q.z|<2 m; smaller = nearer
    clip = torch.stack([x, y, z, torch.ones_like(x)], 1)
    pix = torch.stack([(x + 1) * 0.5 * res, (1 - y) * 0.5 * res], 1)
    return clip, pix, q[:, 2]
def mkcam(yaw=0., pitch=0., roll=0., size=0.4508672, target=(0, 1.434, 0)):
    return dict(yaw=T(math.radians(yaw)), pitch=T(math.radians(pitch)), roll=T(math.radians(roll)), size=T(size), target=T(target))
def raster(clip, tri, res=1024):
    # nvdiffrast image origin is bottom-left; flip y so row 0 = top
    c = clip.clone(); c[:, 1] = -c[:, 1]
    rast, db = dr.rasterize(ctx(), c[None], tri, (res, res))
    return rast, db, c
def srgb2lin(c): return torch.where(c <= 0.04045, c / 12.92, ((c.clamp(min=0.04045) + 0.055) / 1.055) ** 2.4)
def lin2srgb(c): c = c.clamp(min=0); return torch.where(c <= 0.0031308, c * 12.92, 1.055 * c.clamp(min=0.0031308) ** (1 / 2.4) - 0.055)

# ---------------------------------------------------------------- model + landmarks + camera solve
import cv2, json, os
OVAL = [10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
INNER = np.array([i for i in range(468) if i not in OVAL])
R2 = '/home/jade/Documents/vibesong/assets/concepts/charlie_turn_r1'
W15 = '/home/jade/Documents/vibesong/work/charlie_r1'
FH = 374.40625   # Max: face height in px (mediapipe 10->152 on head_front), the unit of all "% of face height" numbers
class Model:
    """all meshes of a character npz as one triangle soup; Body vertices can be replaced (tensor)"""
    PARTS = ['Body', 'Eyes', 'JadeHair', 'JadeJacket', 'JadeTop', 'LashLine', 'Teeth', 'Tongue']
    def __init__(s, path, shapes=None):
        s.D = path if isinstance(path, dict) else load(path); s.off = {}; Vs = []; Ts = []; pid = []; mid = []; o = 0
        for i, n in enumerate(s.PARTS):
            if n not in s.D: continue
            d = s.D[n]; V = d['V'].copy()
            if shapes and 'keys' in d:
                kn = list(d['key_names'])
                for k, w in shapes.items():
                    if k in kn: V += w * (d['keys'][kn.index(k)] - d['keys'][0])
            s.off[n] = o; Vs.append(V); Ts.append(d['tri'] + o); o += len(V)
            pid.append(np.full(len(d['tri']), i)); mid.append(d['tri_mat'])
        s.V = T(np.concatenate(Vs)); s.tri = T(np.concatenate(Ts), torch.int32); s.pid = np.concatenate(pid); s.mid = np.concatenate(mid)
        s.nb = len(s.D['Body']['V'])
        # class per triangle: 1 skin (body skin/face), 2 eye, 3 hair, 4 outfit, 5 lash, 6 mouth interior/teeth/eyebag
        bm = list(s.D['Body']['mats']); c = np.zeros(len(s.pid), np.int32)
        for i, n in enumerate(s.PARTS):
            m = s.pid == i
            if n == 'Body': c[m] = np.where(np.isin(s.mid[m], [bm.index('MH_Skin'), bm.index('MH_Face')]), 1, 6)
            elif n == 'Eyes': c[m] = 2
            elif n in ('CharlieCap','CharlieCurls','JadeHair'): c[m] = 3
            elif n in ('JadeJacket', 'JadeTop'): c[m] = 4
            elif n == 'LashLine': c[m] = 5
            else: c[m] = 6
        s.cls = c
    def ids(s, cam, res=1024, nohair=False, V=None):
        """class-id image (0 = bg) and raster"""
        V = s.V if V is None else V
        tri = s.tri if not nohair else s.tri[torch.as_tensor(~np.isin(s.cls, [3, 5]), device=DEV)]
        cl = s.cls if not nohair else s.cls[~np.isin(s.cls, [3, 5])]
        clip, pix, dep = project(V, cam, res); rast, _, _ = raster(clip, tri, res)
        tid = rast[0, ..., 3].long().cpu().numpy()
        return np.where(tid > 0, cl[np.maximum(tid - 1, 0)], 0), rast, tri
def attach_landmarks(model, render_bgr, cam, lm=None):
    """mediapipe landmarks detected on a render of `model` at `cam` -> (tri index into model.tri, bary) on SKIN triangles; valid mask"""
    sys_path = W15 + '/metric'
    import sys
    if sys_path not in sys.path: sys.path.insert(0, sys_path)
    from detect import detect
    if lm is None: lm = detect(render_bgr)
    res = render_bgr.shape[0]
    ok = model.cls == 1
    tri = model.tri[torch.as_tensor(ok, device=DEV)]; idx = np.nonzero(ok)[0]
    clip, pix, _ = project(model.V, cam, res); rast, _, _ = raster(clip, tri, res)
    r = rast[0].cpu().numpy(); has = r[..., 3] > 0
    ys, xs = np.nonzero(has)
    from scipy.spatial import cKDTree
    kd = cKDTree(np.stack([xs, ys], 1) + 0.5)
    d, j = kd.query(lm[:, :2]); valid = d < 8
    rr = r[ys[j], xs[j]]
    t = idx[rr[:, 3].astype(np.int64) - 1]; bary = np.stack([rr[:, 0], rr[:, 1], 1 - rr[:, 0] - rr[:, 1]], 1)
    return dict(tri=t, bary=bary.astype(np.float32), valid=valid, lm2d=lm)
def lm_points(model, att, V=None):
    V = model.V if V is None else V
    tv = model.tri[torch.as_tensor(att['tri'], device=DEV)].long()
    P = (V[tv] * T(att['bary'])[:, :, None]).sum(1)
    n = torch.linalg.cross(V[tv[:, 1]] - V[tv[:, 0]], V[tv[:, 2]] - V[tv[:, 0]]); n = n / (n.norm(dim=1, keepdim=True) + 1e-12)
    return P, n
def solve_cam(P, N, lm2d, yaw0, sel=INNER, persp=False, iters=600, res=1024, init=None):
    """camera (Godot keys) minimising Huber reprojection of 3D landmark points P (with normals N) on detections lm2d. returns cam dict + residuals (px) on visible landmarks"""
    sel_t = torch.as_tensor(sel, device=DEV); P = P[sel_t].detach(); N = N[sel_t].detach(); tgt = T(lm2d[sel, :2]) * (res / 1024)
    c = P.mean(0)
    p = torch.tensor([math.radians(yaw0), 0, 0, math.log(0.4508672), 0, 0, 0, math.log(2.2)], device=DEV, requires_grad=True) if init is None else torch.tensor(init, device=DEV, requires_grad=True)
    opt = torch.optim.Adam([p], lr=0.01)
    def cam_of(p):
        B = cam_basis(p[0], p[1], p[2])
        cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=c + p[4] * B[0] + p[5] * B[1] + p[6] * B[2])
        if persp:
            cam['dist'] = torch.exp(p[7]); cam['fov'] = 2 * torch.atan(torch.exp(p[3]) / 2 / cam['dist'])
        return cam
    for it in range(iters):
        opt.zero_grad(); cam = cam_of(p); _, pix, _ = project(P, cam, res)
        vis = ((N @ cam_basis(p[0], p[1], p[2])[2]).detach() > 0.2).float()
        r = (pix - tgt).norm(dim=1); d = 5.0
        loss = (vis * torch.where(r < d, 0.5 * r ** 2, d * (r - 0.5 * d))).sum() / vis.sum()
        loss.backward(); opt.step()
        if it == 400:
            for g in opt.param_groups: g['lr'] = 0.002
    cam = {k: v.detach() for k, v in cam_of(p).items()}
    _, pix, _ = project(P, cam, res); r = (pix - tgt).norm(dim=1) * (1024 / res)
    return cam, r.cpu().numpy(), vis.cpu().numpy() > 0, p.detach().cpu().numpy()
def cam_to_shot(cam, name, res=1024, shapes=None, extra=None):
    d = dict(name=name, yaw=math.degrees(float(cam['yaw'])), pitch=math.degrees(float(cam['pitch'])), roll=math.degrees(float(cam['roll'])),
             target=[float(x) for x in cam['target']], res=[res, res], pose={"LeftArm": [0, 0, -68], "RightArm": [0, 0, 68]}, shapes=shapes or {})
    if cam.get('fov') is not None: d['fov'] = math.degrees(float(cam['fov'])); d['dist'] = float(cam['dist'])
    else: d['ortho'] = float(cam['size'])
    if extra: d.update(extra)
    return d
def shot_to_cam(d):
    cam = mkcam(d.get('yaw', 0), d.get('pitch', 0), d.get('roll', 0), d.get('ortho', 0.45), d['target'])
    if 'fov' in d: cam['fov'] = T(math.radians(d['fov'])); cam['dist'] = T(d['dist'])
    return cam
