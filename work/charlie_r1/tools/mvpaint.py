"""mvpaint.py TAG REGION [views=v1,v2] [protect=0.55] [strength=1] : Opus interim (2026-12-05). Multi-view region repaint.
Like feature_paint.py, but each texel takes a facing-weighted AVERAGE of the albedo implied by every listed view
(ref / SH shade), and texels the front view sees head-on (n.front > protect) are left alone unless head_front is listed.
Use for 3/4-only tells (nostril blob, jaw facet, mouth-corner marks, near-eye white patch) without moving the front.
Edits build/TAG_tex_final.png in place (backup TAG_tex_final_pre_mv_REGION.png)."""
from pathlib import Path
import sys, shutil
import cv2
import numpy as np
from scipy.ndimage import map_coordinates
from fitlib import Scene, T, DEV, W15, R2, vnormals, torch, dr, ctx, shot_to_cam, cam_basis, project, sh9, F, json

tag, region = sys.argv[1:3]
opt = dict(a.split('=', 1) for a in sys.argv[3:] if '=' in a)
views = opt.get('views', 'head_q34_l,head_q34_r').split(',')
protect = float(opt.get('protect', '0.55')); strength = float(opt.get('strength', '1'))
root = Path(W15)
st = np.load(root / f'build/{tag}_fit.npz'); scene = Scene(root / 'build/r13d_base.npz')
body = T(st['Vb']); tri = scene.btri.long(); normals = vnormals(body, scene.ntri); sh = T(st['sh'])
shots = {s['name']: s for s in json.load(open(root / f'build/{tag}_shots.json'))}
texture_file = str(root / f'build/{tag}_tex_final.png')
shutil.copy(texture_file, str(root / f'build/{tag}_tex_final_pre_mv_{region}.png'))
texture = cv2.imread(texture_file).astype(np.float32); H, W = texture.shape[:2]
acc = np.zeros((H, W, 3), np.float32); wsum = np.zeros((H, W), np.float32)
face_tri = tri[(scene.tri_inner < .5) & (body[tri][:, :, 1].mean(1) > (1.20 if region == 'neck' else 1.335))]

def depth_info(cam):
    basis = cam_basis(cam['yaw'], cam['pitch'], cam['roll'])
    fc = face_tri[(torch.linalg.cross(body[face_tri[:, 1]] - body[face_tri[:, 0]], body[face_tri[:, 2]] - body[face_tri[:, 0]]) @ basis[2]) > 0]
    clip, _, depth = project(body, cam, 2048); clip[:, 1] *= -1
    rast, _ = dr.rasterize(ctx(), clip[None], fc.int(), (2048, 2048))
    z, _ = dr.interpolate(depth[:, None].contiguous()[None], rast, fc.int())
    return basis, z[0, :, :, 0]

def visible(pos, cam, z):
    _, pix, depth = project(pos, cam, 2048); xy = pix.long().clamp(0, 2047)
    return (pix >= 0).all(1) & (pix < 2048).all(1) & (depth >= z[xy[:, 1], xy[:, 0]] - .0007), pix * .5

def region_weights(view, ref):
    lm = np.load(root / f'metric/ref/{view}_mp.npy'); m = np.load(root / f'metric/ref/{view}_masks.npz')
    w = np.zeros(ref.shape[:2], np.float32); P = lambda i: tuple(lm[i, :2].astype(int))
    if region == 'nose':        # alae + nostrils + tip
        for i in (4, 129, 358, 98, 327, 2): cv2.circle(w, P(i), 26, 1, -1)
    elif region == 'mouthc':    # mouth corners
        for i in (61, 291): cv2.circle(w, P(i), 22, 1, -1)
    elif region == 'jaw':       # jaw line band
        ids = [234, 93, 132, 58, 172, 136, 150, 149, 176, 148, 152, 377, 400, 378, 379, 365, 397, 288, 361, 323, 454]
        cv2.polylines(w, [lm[ids, :2].astype(np.int32)], False, 1, 46)
    elif region == 'bridge':    # nose bridge + dorsum (speckle trail)
        cv2.polylines(w, [lm[[168, 6, 197, 195, 5, 4], :2].astype(np.int32)], False, 1, 34)
    elif region == 'cheek':
        for i in (50, 280, 205, 425): cv2.circle(w, P(i), 45, 1, -1)
    elif region == 'eyeskin':   # skin ring round both eyes, the openings themselves excluded
        for ring in ([33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246], [362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398]):
            c = lm[ring, :2].mean(0); cv2.ellipse(w, tuple(c.astype(int)), (62, 44), 0, 0, 360, 1, -1)
        w *= 1 - cv2.dilate((m['sclera'] | m['dark']).astype(np.uint8), np.ones((9, 9), np.uint8))
    elif region == 'face':
        w[:] = 1
    elif region == 'neck':      # visible neck skin below the chin (skin mask minus face mask), for the jagged jaw/neck seam
        w = (m['skin'] & ~m['face']).astype(np.float32); w[:int(lm[152, 1]) - 10] = 0
        return cv2.GaussianBlur(w, (0, 0), 6) * cv2.erode(m['skin'].astype(np.uint8), np.ones((7, 7), np.uint8))
    elif region == 'face2':     # whole face minus eyes, lashes, brows, hair edges (dark/sclera/other masks grown 15 px): no lash/hair darkness on the skin
        w[:] = 1; w *= 1 - cv2.dilate((m['sclera'] | m['dark'] | m['other']).astype(np.uint8), np.ones((int(opt.get('fdil', 31)),) * 2, np.uint8))
    else:
        raise ValueError(region)
    return cv2.GaussianBlur(w, (0, 0), 6) * cv2.erode(m['face'].astype(np.uint8), np.ones((7, 7), np.uint8))

front = shot_to_cam(shots['head_front']); fb, fdepth = depth_info(front)
PV = [v_ for v_ in opt.get('protect_views', '').split(',') if v_]; pv_t = float(opt.get('protect2', '0.35'))   # protect_views=head_q34_l,head_q34_r : keep texels those views see (facing > protect2)
PVD = [(shot_to_cam(shots[v_]),) + depth_info(shot_to_cam(shots[v_])) for v_ in PV]
for view in views:
    cam = shot_to_cam(shots[view]); basis, depth = depth_info(cam)
    tnorm = torch.linalg.cross(body[tri[:, 1]] - body[tri[:, 0]], body[tri[:, 2]] - body[tri[:, 0]])
    ymin_ = 1.20 if region == 'neck' else 1.335
    sel = (scene.tri_inner < .5) & (tnorm @ basis[2] > 0) & (body[tri][:, :, 1].mean(1) > ymin_) & (T(scene.cls['face'], torch.bool) | (region == 'neck'))
    triangles = tri[sel]; uv = scene.buv.reshape(-1, 3, 2)[sel].reshape(-1, 2)
    clip = torch.cat((uv * 2 - 1, torch.zeros_like(uv[:, :1]), torch.ones_like(uv[:, :1])), 1)
    idx = torch.arange(len(uv), device=DEV, dtype=torch.int32).reshape(-1, 3)
    ref = cv2.imread(str(Path(R2) / f'{view}.png')); weights = region_weights(view, ref); count = 0
    for lo in range(0, H, 256):
        size = min(256, H - lo); cl = clip.clone(); cl[:, 1] = ((clip[:, 1] + 1) * H / 2 - lo) * 2 / size - 1
        r, _ = dr.rasterize(ctx(), cl[None], idx, (size, W)); use = r[0, :, :, 3] > 0
        val, _ = dr.interpolate(torch.cat([body, normals], 1)[triangles].reshape(-1, 6).contiguous()[None], r, idx)
        pos, n = val[0][use].split(3, dim=1)
        if not len(pos): continue
        n = F.normalize(n, dim=1); vis, pix = visible(pos, cam, depth)
        if view != 'head_front':
            vis &= ~((n @ fb[2]) > protect)
        for cam_p, b_p, d_p in PVD:
            vp_, _ = visible(pos, cam_p, d_p); vis &= ~(vp_ & ((n @ b_p[2]) > pv_t))
        xx, yy = pix.round().long().clamp(0, 1023).T
        w = T(weights)[yy, xx] * vis * ((n @ basis[2] - .18) / .45).clamp(0, 1)
        pick = w > .005
        if not pick.any(): continue
        shade = (sh9(n[pick] @ basis.T)[:, :, None] * sh).sum(1).clamp(.25, 2)
        point = pix[pick].cpu().numpy(); xy = [point[:, 1] - .5, point[:, 0] - .5]
        rgb = np.stack([map_coordinates(ref[:, :, ch], xy, order=1, mode='nearest') for ch in (2, 1, 0)], 1) / 255.
        lin = np.where(rgb < .04045, rgb / 12.92, ((rgb + .055) / 1.055) ** 2.4) / shade.cpu().numpy()
        col = (np.where(lin < .00313, lin * 12.92, 1.055 * lin.clip(0, 1) ** (1 / 2.4) - .055)[:, ::-1] * 255).astype(np.float32)
        y, x = torch.where(use); y = (H - 1 - lo - y[pick]).cpu().numpy(); x = x[pick].cpu().numpy(); ww = w[pick].cpu().numpy()
        np.add.at(acc, (y, x), col * ww[:, None]); np.add.at(wsum, (y, x), ww); count += len(x)
    print(region, view, count, flush=True)
m = wsum > 1e-4; avg = np.zeros_like(acc); avg[m] = acc[m] / wsum[m][:, None]
a = (np.clip(wsum, 0, 1) * strength)[..., None]
out = np.where(m[..., None], texture * (1 - a) + avg * a, texture)
cv2.imwrite(texture_file, np.rint(out).clip(0, 255).astype(np.uint8)); print('texels', int(m.sum()))
