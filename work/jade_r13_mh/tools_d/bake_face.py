# blender -b build/TAG.blend -P tools_d/bake_face.py -- TAG [res_w]
# r13d face colour: for every texel of the MH_Face UV, take G's texture colour at the nearest point of G (remapped G saved by wrap.py);
# where G is farther than ~6 mm (or missing) keep the r13c procedural texture. Writes tex/TAG/face.png, repoints MH_Face, re-exports build/TAG.glb.
import bpy, sys, os, json, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R = '/home/jade/Documents/vibesong/work/jade_r13_mh'
DELIGHT = 0.7
SCALP_UP = 0.003
a = sys.argv[sys.argv.index('--') + 1:]; TAG = a[0]; W = int(a[1]) if len(a) > 1 and a[1].isdigit() else 4096; H = W // 2
def sstep(a_, b_, x): t = np.clip((x - a_) / (b_ - a_), 0, 1); return t * t * (3 - 2 * t)
g = np.load(f'{R}/d/g_h.npz'); wr = np.load(f'{R}/d/{TAG}_wrap.npz'); GV = wr['GV'].astype(np.float64); GT = g['tri']; TUV = g['tuv']
bvh = BVHTree.FromPolygons([tuple(v) for v in GV], [tuple(t) for t in GT])
gi = bpy.data.images.load(f'{R}/d/g_tex.png'); gw, gh = gi.size; gp = np.zeros(gw * gh * 4, dtype=np.float32); gi.pixels.foreach_get(gp); gp = gp.reshape(gh, gw, 4)[..., :3]
body = bpy.data.objects['Body']; me = body.data; n = len(me.vertices)
P = np.zeros(n * 3); me.shape_keys.key_blocks[0].data.foreach_get('co', P); P = P.reshape(-1, 3)
mats = [s.material.name for s in body.material_slots]; fi = mats.index('MH_Face')
me.calc_loop_triangles(); uvd = me.uv_layers.active.data
old = None; mat = bpy.data.materials['MH_Face']
for nd in mat.node_tree.nodes:
    if nd.type == 'TEX_IMAGE' and nd.image: old = nd
ow, oh = old.image.size; op = np.zeros(ow * oh * 4, dtype=np.float32); old.image.pixels.foreach_get(op); op = op.reshape(oh, ow, 4)[..., :3]
if (ow, oh) != (W, H): op = op[(np.arange(H) * oh // H)][:, (np.arange(W) * ow // W)]
out = op.copy(); cov = np.zeros((H, W), bool); pos = np.zeros((H, W, 3), dtype=np.float32)
for lt in me.loop_triangles:
    if lt.material_index != fi: continue
    uv = np.array([uvd[l].uv[:] for l in lt.loops]) * [W, H]; p3 = P[list(lt.vertices)]
    x0, y0 = np.floor(uv.min(0)).astype(int) - 1; x1, y1 = np.ceil(uv.max(0)).astype(int) + 1
    x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, W - 1), min(y1, H - 1)
    if x1 < x0 or y1 < y0 or (x1 - x0) > W // 2: continue
    xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
    d = (uv[1, 1] - uv[2, 1]) * (uv[0, 0] - uv[2, 0]) + (uv[2, 0] - uv[1, 0]) * (uv[0, 1] - uv[2, 1])
    if abs(d) < 1e-9: continue
    b0 = ((uv[1, 1] - uv[2, 1]) * (xs - uv[2, 0]) + (uv[2, 0] - uv[1, 0]) * (ys - uv[2, 1])) / d; b1 = ((uv[2, 1] - uv[0, 1]) * (xs - uv[2, 0]) + (uv[0, 0] - uv[2, 0]) * (ys - uv[2, 1])) / d; b2 = 1 - b0 - b1
    m = (b0 >= -0.02) & (b1 >= -0.02) & (b2 >= -0.02)
    yy = (ys[m] - 0.5).astype(int); xx = (xs[m] - 0.5).astype(int)
    pos[yy, xx] = b0[m][:, None] * p3[0] + b1[m][:, None] * p3[1] + b2[m][:, None] * p3[2]; cov[yy, xx] = True
ys, xs = np.where(cov); N = len(ys); print('BAKE texels', N)
ti = np.zeros(N, dtype=np.int64); hp = np.zeros((N, 3)); dist = np.full(N, 1.0)
pp = pos[ys, xs].astype(np.float64)
for k in range(N):
    h = bvh.find_nearest(Vector(pp[k]), 0.012)
    if h[0] is not None: ti[k] = h[2]; hp[k] = h[0]; dist[k] = h[3]
tv = GV[GT[ti]]; v0 = tv[:, 1] - tv[:, 0]; v1 = tv[:, 2] - tv[:, 0]; v2 = hp - tv[:, 0]
d00 = (v0 * v0).sum(1); d01 = (v0 * v1).sum(1); d11 = (v1 * v1).sum(1); d20 = (v2 * v0).sum(1); d21 = (v2 * v1).sum(1); den = d00 * d11 - d01 * d01 + 1e-20
bv = (d11 * d20 - d01 * d21) / den; bw = (d00 * d21 - d01 * d20) / den; bu = 1 - bv - bw
uvh = TUV[ti, 0] * bu[:, None] + TUV[ti, 1] * bv[:, None] + TUV[ti, 2] * bw[:, None]
fx = np.clip(uvh[:, 0] % 1.0 * gw - 0.5, 0, gw - 1.001); fy = np.clip(uvh[:, 1] % 1.0 * gh - 0.5, 0, gh - 1.001); ix = fx.astype(int); iy = fy.astype(int); ax = (fx - ix)[:, None]; ay = (fy - iy)[:, None]
gc = gp[iy, ix] * (1 - ax) * (1 - ay) + gp[iy, ix + 1] * ax * (1 - ay) + gp[iy + 1, ix] * (1 - ax) * ay + gp[iy + 1, ix + 1] * ax * ay
al = sstep(0.008, 0.004, dist)
gsk = (gc[:, 0] > 0.5) & (gc[:, 1] > 0.28) & (gc[:, 0] - gc[:, 2] > 0.10)
# fallback where G is not on the surface: r13c scalp paint where that is dark (scalp), otherwise skin colour diffused in from the valid skin texels
val = np.zeros((H, W), bool); val[ys, xs] = (al > 0.6) & gsk
# de-light G's skin: its texture carries baked side shading; flatten the low-frequency luminance toward the median (keeps blush/detail)
Lg = gc @ np.array([0.3, 0.59, 0.11]); Lim = np.zeros((H, W), dtype=np.float32); Lim[ys, xs] = Lg; lc_ = [Lim * val]; lw_ = [val.astype(np.float32)]
while lc_[-1].shape[0] > 4:
    c_, w_ = lc_[-1], lw_[-1]; h2, w2 = c_.shape[0] // 2, c_.shape[1] // 2
    lc_.append(c_[:h2 * 2, :w2 * 2].reshape(h2, 2, w2, 2).sum((1, 3))); lw_.append(w_[:h2 * 2, :w2 * 2].reshape(h2, 2, w2, 2).sum((1, 3)))
lvl = min(6, len(lc_) - 1); Ls = lc_[lvl] / np.maximum(lw_[lvl], 1e-6); Ls[lw_[lvl] < 1] = np.nan
for _ in range(3):
    pad = np.pad(Ls, 1, mode='edge'); st = np.stack([pad[1:-1, 1:-1], pad[:-2, 1:-1], pad[2:, 1:-1], pad[1:-1, :-2], pad[1:-1, 2:]]); Ls = np.nanmean(st, 0)
Lmed = float(np.nanmedian(Ls)); Ls = np.nan_to_num(Ls, nan=Lmed); f_ = 2 ** lvl
iy_ = np.clip((ys / f_ - 0.5), 0, Ls.shape[0] - 1.001); ix_ = np.clip((xs / f_ - 0.5), 0, Ls.shape[1] - 1.001); i0, j0 = iy_.astype(int), ix_.astype(int); ay_, ax_ = iy_ - i0, ix_ - j0
Lsm = Ls[i0, j0] * (1 - ay_) * (1 - ax_) + Ls[i0 + 1, j0] * ay_ * (1 - ax_) + Ls[i0, j0 + 1] * (1 - ay_) * ax_ + Ls[i0 + 1, j0 + 1] * ay_ * ax_
Lmed = float(np.median(Lsm[gsk & (al > 0.6)])); gain = np.clip((Lmed / np.maximum(Lsm, 1e-3)) ** DELIGHT, 0.8, 1.5); gc = np.where(gsk[:, None], np.clip(gc * gain[:, None], 0, 1), gc)
print('BAKE delight Lmed', round(Lmed, 3), 'gain pct 5/50/95', np.percentile(gain[gsk], [5, 50, 95]).round(2))
base = np.zeros((H, W, 3), dtype=np.float32); base[ys, xs] = gc; base[~val] = 0
lv_c = [base]; lv_w = [val.astype(np.float32)]
while lv_c[-1].shape[0] > 4:
    c_, w_ = lv_c[-1], lv_w[-1]; h2, w2 = c_.shape[0] // 2, c_.shape[1] // 2
    cw = (c_ * w_[..., None])[:h2 * 2, :w2 * 2].reshape(h2, 2, w2, 2, 3).sum((1, 3)); ww = w_[:h2 * 2, :w2 * 2].reshape(h2, 2, w2, 2).sum((1, 3))
    lv_c.append(cw / np.maximum(ww, 1e-6)[..., None]); lv_w.append(np.minimum(ww, 1.0))
fill = lv_c[-1]
for c_, w_ in zip(lv_c[-2::-1], lv_w[-2::-1]):
    up = np.repeat(np.repeat(fill, 2, 0), 2, 1); up = np.pad(up, ((0, c_.shape[0] - up.shape[0]), (0, c_.shape[1] - up.shape[1]), (0, 0)), mode='edge')
    up = (up + np.roll(up, 1, 0) + np.roll(up, -1, 0) + np.roll(up, 1, 1) + np.roll(up, -1, 1)) / 5.0
    fill = c_ * w_[..., None] + up * (1 - w_[..., None])
dark = op.mean(2) < 0.25
fb = np.where(dark[..., None], op, fill)
out = fb.copy()
# non-skin samples (hair lying on the cheek/neck, collar) only count inside the frontal face box (brows, lashes, lips, nostrils) or where the fallback is scalp
EZ = 1.4788; box = (np.abs(pp[:, 0]) < 0.074) & (pp[:, 2] > 1.385) & (pp[:, 2] < EZ + 0.043) & (pp[:, 1] < -0.045)
al = np.where(gsk | box | dark[ys, xs], al, 0.0)
# bolder brows (r2's are darker than G's texture): deepen non-skin samples above the eyes
brow = box & ~gsk & (pp[:, 2] > EZ + 0.014) & (np.abs(pp[:, 0]) < 0.060); gc = np.where(brow[:, None], gc * 0.55, gc)
# soften the G/fill boundary: blur alpha in UV space
A = np.zeros((H, W), dtype=np.float32); A[ys, xs] = al
for _ in range(3):
    A = (A + np.roll(A, 3, 0) + np.roll(A, -3, 0) + np.roll(A, 3, 1) + np.roll(A, -3, 1) + np.roll(A, 6, 0) + np.roll(A, -6, 0) + np.roll(A, 6, 1) + np.roll(A, -6, 1)) / 9.0
al = np.where(gsk, np.minimum(al, A[ys, xs] * 1.0 + 0.0), al) if True else al
# lower face: G's near-black lip-line / nostril texels land as specks on the wrapped lips -> soften them to a warm shadow of the local skin fill
_lf = (pp[:, 2] < EZ - 0.03) & (gc.mean(1) < 0.36); gc = np.where(_lf[:, None], fill[ys, xs] * np.array([0.93, 0.84, 0.84]), gc); print('BAKE softened dark lower-face texels', int(_lf.sum()))
a3 = al[:, None]; out[ys, xs] = fb[ys, xs] * (1 - a3) + gc * a3
# scalp above the turnaround's hairline is painted hair-dark, so any head surface the hair shell leaves uncovered reads as hair, not as a pale jagged patch
_th = np.degrees(np.arctan2(np.abs(pp[:, 0]), -(pp[:, 1] + 0.02))); _hz = np.interp(_th, [0, 25, 45, 62, 74, 82, 95, 180], [1.575, 1.573, 1.562, 1.540, 1.505, 1.47, 1.445, 1.40]) + SCALP_UP
_sa = np.clip((pp[:, 2] - _hz) / 0.004, 0, 1)[:, None]; out[ys, xs] = out[ys, xs] * (1 - _sa) + np.array([0.035, 0.032, 0.034]) * _sa
# dilate the baked area a few texels over seams
for _ in range(6):
    m2 = cov.copy(); acc = np.zeros_like(out); cnt = np.zeros((H, W))
    for dy_, dx_ in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        sh = np.roll(cov, (dy_, dx_), (0, 1)); acc += np.roll(out, (dy_, dx_), (0, 1)) * sh[..., None]; cnt += sh
    new = (~cov) & (cnt > 0); out[new] = acc[new] / cnt[new][:, None]; cov = cov | new
os.makedirs(f'{R}/tex/{TAG}', exist_ok=True)
im = bpy.data.images.new('face_d', W, H, alpha=False); px = np.ones((H, W, 4), dtype=np.float32); px[..., :3] = out; im.pixels.foreach_set(px.ravel()); im.filepath_raw = f'{R}/tex/{TAG}/face.png'; im.file_format = 'PNG'; im.save()
old.image = bpy.data.images.load(f'{R}/tex/{TAG}/face.png')
# neck/body skin colour = median baked colour on the lower jaw/neck texels
nk = (pp[:, 2] < 1.40) & (dist < 0.003)
if nk.sum() > 50:
    c = np.median(gc[nk], 0); print('BAKE neck colour (image space)', c.round(3)); json.dump(dict(neck=c.tolist()), open(f'{R}/tex/{TAG}/skin.json', 'w'))
    lin = [((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c.tolist()]
    for nd in bpy.data.materials['MH_Skin'].node_tree.nodes:
        if nd.type == 'BSDF_PRINCIPLED': nd.inputs['Base Color'].default_value = (*lin, 1.0)
bpy.ops.wm.save_as_mainfile(filepath=f'{R}/build/{TAG}.blend')
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.type in ('MESH', 'ARMATURE'): o.select_set(True)
bpy.ops.export_scene.gltf(filepath=f'{R}/build/{TAG}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_morph=True, export_morph_normal=False, export_skins=True, export_animations=False, export_def_bones=False, export_image_format='AUTO')
print('BAKED', TAG)
