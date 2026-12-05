# texpick.py TAG VIEW x0 y0 x1 y1 : r3 debug. Which Body triangles are visible in a pixel box of the full 1024 render of VIEW (fit camera),
# their facing (n.v), texel bbox in TAG_tex_final.png, and a debug sheet scratchpad/texpick.jpg: render crop (shaded by n.v, picked tris red) | texture crop with the picked texels.
import sys, json; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
from fitlib import *
import nvdiffrast.torch as dr
TAG, V = sys.argv[1], sys.argv[2]; x0, y0, x1, y1 = [int(a) for a in sys.argv[3:7]]
st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); S = Scene(f'{W15}/build/r13d_base.npz'); Vb = T(st['Vb']); tri = S.btri.long()
p = T(st['cam_' + V]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + V]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
Ve = S.eyes(T(st['ec']), T(st['es']), T(st['gaze_' + V])); Vall = torch.cat([Vb, Ve]); ta = torch.cat([tri, S.etri.long() + len(Vb)]).int()
clip, _, _ = project(Vall, cam, 1024); c = clip.clone(); c[:, 1] = -c[:, 1]; rast, _ = dr.rasterize(ctx(), c[None], ta, (1024, 1024)); tid = (rast[0, ..., 3].long() - 1).cpu().numpy()
fn = F.normalize(torch.cross(Vb[tri[:, 1]] - Vb[tri[:, 0]], Vb[tri[:, 2]] - Vb[tri[:, 0]], dim=1), dim=1); nv = (fn @ B.T)[:, 2].cpu().numpy()
box = tid[y0:y1, x0:x1]; ids, cnt = np.unique(box[(box >= 0) & (box < len(tri))], return_counts=True)
uv = S.buv.reshape(len(tri), 3, 2).cpu().numpy(); tex = cv2.imread(f'{W15}/build/{TAG}_tex_final.png'); H, W = tex.shape[:2]
inner = S.tri_inner.cpu().numpy()
print('tris', len(ids)); [print(int(i), int(n), 'n.v %.2f' % nv[i], 'inner', int(inner[i]), 'uv', np.round(uv[i].mean(0), 4), 'verts', tri[i].tolist()) for i, n in zip(ids, cnt)]
u = uv[ids].reshape(-1, 2); ux0, ux1 = int(u[:, 0].min() * W) - 40, int(u[:, 0].max() * W) + 40; vy0, vy1 = int((1 - u[:, 1].max()) * H) - 40, int((1 - u[:, 1].min()) * H) + 40
print('texel box', ux0, vy0, ux1, vy1)
tc = tex[max(vy0, 0):vy1, max(ux0, 0):ux1].copy(); m = np.zeros(tex.shape[:2], np.uint8)
for i in ids: cv2.fillPoly(m, [np.round(np.stack([uv[i][:, 0] * W, (1 - uv[i][:, 1]) * H], 1)).astype(np.int32)], 1)
tcm = tc.copy(); mm = m[max(vy0, 0):vy1, max(ux0, 0):ux1] > 0; tcm[mm] = (0.5 * tcm[mm] + [0, 0, 127]).astype(np.uint8)
shade = np.where(tid >= 0, 0, 0).astype(np.float32); ok = (tid >= 0) & (tid < len(tri)); shade[ok] = nv[tid[ok]]
g = (np.clip(shade, 0, 1) * 255).astype(np.uint8); g = cv2.cvtColor(g, cv2.COLOR_GRAY2BGR); pk = np.isin(tid, ids); g[pk] = (0.5 * g[pk] + [0, 0, 127]).astype(np.uint8)
cy, cx = (y0 + y1) // 2, (x0 + x1) // 2; gc = g[cy - 40:cy + 40, cx - 40:cx + 40]; gc = cv2.resize(gc, (320, 320), interpolation=cv2.INTER_NEAREST)
s_ = 320 / max(tc.shape[:2]); a_ = cv2.resize(tc, None, fx=s_, fy=s_); b_ = cv2.resize(tcm, None, fx=s_, fy=s_)
h_ = max(320, a_.shape[0]); pad = lambda im: np.pad(im, ((0, h_ - im.shape[0]), (0, 0), (0, 0)))
cv2.imwrite('/home/jade/Documents/vibesong/work/max_r1/tmp/texpick.jpg', np.hstack([pad(gc), pad(a_), pad(b_)]))
