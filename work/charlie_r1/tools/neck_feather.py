"""neck_feather.py TAG [px=48] [ymin=0.55] : Opus interim (2026-12-05). Below the face UV island the body triangles all sample ONE flat swatch
(fitlib.SW['body']), so the neck shows a jagged seam where the face-island triangles end (judges' "neck/jaw texture seams").
Feathers the face island towards the body swatch colour over its last px texels (distance from the island border), only in atlas rows
below ymin*H (neck / under-jaw). Backup TAG_tex_final_pre_neck.png."""
import sys, shutil
from fitlib import Scene, T, DEV, W15, torch, dr, ctx, np, cv2
TAG = sys.argv[1]; o = dict(a.split('=', 1) for a in sys.argv[2:] if '=' in a); PX = float(o.get('px', 48)); YMIN = float(o.get('ymin', 0.55))
SW = dict(body=(0.03, 0.05))
p = f'{W15}/build/{TAG}_tex_final.png'; shutil.copy(p, f'{W15}/build/{TAG}_tex_final_pre_neck.png'); a = cv2.imread(p).astype(np.float32); H, W = a.shape[:2]
S = Scene(f'{W15}/build/r13d_base.npz'); sel = T(S.cls['face'], torch.bool) & (S.tri_inner < .5)
uv = S.buv.reshape(-1, 3, 2)[sel].reshape(-1, 2); clip = torch.cat((uv * 2 - 1, torch.zeros_like(uv[:, :1]), torch.ones_like(uv[:, :1])), 1)
idx = torch.arange(len(uv), device=DEV, dtype=torch.int32).reshape(-1, 3)
r, _ = dr.rasterize(ctx(), clip[None], idx, (H, W)); isl = (r[0, :, :, 3] > 0).cpu().numpy()[::-1].astype(np.uint8)   # atlas rows top-down
isl = cv2.morphologyEx(isl, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
d = cv2.distanceTransform(isl, cv2.DIST_L2, 5)
x, y = int(SW['body'][0] * W), int((1 - SW['body'][1]) * H); col = a[y - 10:y + 10, x - 10:x + 10].reshape(-1, 3).mean(0)
w = np.clip(1 - d / PX, 0, 1) * isl; w[:int(H * YMIN)] = 0; w[int(H * 0.85):] = 0; w = cv2.GaussianBlur(w, (0, 0), 3)[..., None]
a = a * (1 - w) + col[None, None] * w
cv2.imwrite(p, np.rint(a).clip(0, 255).astype(np.uint8)); print('neck_feather', TAG, 'texels', int((w[..., 0] > 0.05).sum()), 'swatch', col.round(1))
