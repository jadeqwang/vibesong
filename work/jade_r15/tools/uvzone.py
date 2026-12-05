# uvzone.py TAG REGION [zoom=8] : r20 defect hunting. Rasterises Body of build/TAG_base.npz at the region's zoom cameras (metric/out/TAG/region[_zN]/REGION_shots.json) and
# overlays on the Godot zoom render: wire edges (grey), triangles whose uvs are in the nose island (green), the lip swatch (blue), any other swatch / tiny-uv triangle (red),
# and triangles with a stretched uv (uv edge > 0.08: yellow = half-quad / cross-texture smear). -> log/uvzone_TAG_REGION.jpg
import sys, os, json; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from r15lib import *
TAG, REG = sys.argv[1], sys.argv[2]; Z = int(dict(a.split('=') for a in sys.argv[3:] if '=' in a).get('zoom', 8)); rd = f'{W15}/metric/out/{TAG}/region' + ('' if Z == 4 else f'_z{Z}')
b = load(f'{W15}/build/{TAG}_base.npz')['Body']; V = T(b['V']); tri = b['tri']; uv = b['loop_uv'][b['tri_loop']]; nT = len(tri)
uc = uv.mean(1); ext = (uv.max(1) - uv.min(1)).max(1); e1 = uv[:, 1] - uv[:, 0]; e2 = uv[:, 2] - uv[:, 0]; area = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0])
isl = (uc[:, 0] > 0.69) & (uc[:, 0] < 0.96) & (uc[:, 1] < 0.15); lipsw = (uc[:, 0] >= 0.96) & (uc[:, 1] < 0.06); sw = (area < 1e-9) & ~lipsw; stretch = (ext > 0.08) & ~sw
col = np.zeros((nT, 3), np.float32); col[isl] = (0, 1, 0); col[lipsw] = (1, 0, 0); col[sw] = (0, 0, 1); col[stretch] = (0, 1, 1)   # BGR
print('UVZONE tris island', int(isl.sum()), 'lip swatch', int(lipsw.sum()), 'other swatch', int(sw.sum()), 'stretched', int(stretch.sum()))
rows = []
for sh in json.load(open(f'{rd}/{REG}_shots.json'))[1:]:
    cam = shot_to_cam(sh); clip, pixv, _ = project(V, cam, 1024); pv = pixv.cpu().numpy()[tri]; a2 = (pv[:, 1, 0] - pv[:, 0, 0]) * (pv[:, 2, 1] - pv[:, 0, 1]) - (pv[:, 1, 1] - pv[:, 0, 1]) * (pv[:, 2, 0] - pv[:, 0, 0])
    ff = a2 < 0 if 'cull' in sys.argv else np.ones(nT, bool); fi = np.nonzero(ff)[0]; rast, _, _ = raster(clip, T(tri[fi], torch.int32), 1024); r = rast[0].cpu().numpy(); tid = r[..., 3].astype(np.int64) - 1; tid = np.where(tid >= 0, fi[np.clip(tid, 0, None)], -1); bc = r[..., :2]
    ren = cv2.imread(f'{rd}/{sh["name"]}.png').astype(np.float32) / 255; c = col[np.clip(tid, 0, None)]; has = (c.sum(-1) > 0) & (tid >= 0)
    ov = ren.copy(); ov[has] = 0.5 * ren[has] + 0.5 * c[has]; w = np.minimum(np.minimum(bc[..., 0], bc[..., 1]), 1 - bc[..., 0] - bc[..., 1]); edge = (w < 0.03) & (tid >= 0); ov[edge] = ov[edge] * 0.6 + 0.2
    w3 = np.stack([bc[..., 0], bc[..., 1], 1 - bc[..., 0] - bc[..., 1]], -1); puv = (uv[np.clip(tid, 0, None)] * w3[..., None]).sum(-2); tex = cv2.imread(f'{W15}/build/{TAG}_tex_final.png'); th, tw = tex.shape[:2]
    alb = cv2.remap(tex, (puv[..., 0] * tw - 0.5).astype(np.float32), ((1 - puv[..., 1]) * th - 0.5).astype(np.float32), cv2.INTER_LINEAR).astype(np.float32) / 255; alb[tid < 0] = (1, 0, 1)
    if 'tint' in sys.argv: alb[has] = 0.8 * alb[has] + 0.2 * c[has]
    np.save(f'{rd}/{sh["name"]}_puv.npy', puv.astype(np.float32)); rows.append(np.hstack([ren, ov, alb])); np.save(f'{rd}/{sh["name"]}_tid.npy', tid.astype(np.int32))
cv2.imwrite(f'{W15}/log/uvzone_{TAG}_{REG}' + ('_cull' if 'cull' in sys.argv else '') + '.jpg', (np.vstack(rows) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90])
