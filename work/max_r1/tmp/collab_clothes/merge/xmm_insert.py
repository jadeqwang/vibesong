# xmm merge: put the R8 real collar (xmc_collar_real output on Astra's main shirt piece) onto Astra's ah10c build.
# - Astra's own collar piece (1008 faces) is dropped from the MaxShirt index list (vertices/other pieces untouched)
# - new mesh MaxCollar (skin 0, Astra's shirt material 41) appended; its UV patch (x 1688-2040, y 12-380) is painted into a copy of
#   Astra's shirt atlas (collar_along stripes + root line + collar_edge_mask shade), and the shirt texture is repointed to that copy
# - collar skin weights: nearest main-shirt vertex on the same side among the neckline-zone verts (z > zmin), Head weight -> Neck
# usage: xmm_insert.py AH10C.glb SHIRT_IN.npz COLLAR.npz OUT.glb [period=0.030 blue=183,161,148 cream=184,189,198 edge_mm=3 edge_k=0.45]
import sys, json, numpy as np, cv2, trimesh
D = '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes'
sys.path.insert(0, f'{D}/torso/tools'); sys.path.insert(0, f'{D}/male'); sys.path.insert(0, f'{D}/merge')
import xmc_glb; from xmc_glb import GLB; import xmc_glbappend2 as ga; from _raster_field import raster_field
xmc_glb.NC['MAT4'] = 16
C, SI, CO, OUT = sys.argv[1:5]
P = dict(period=0.030, blue='183,161,148', cream='184,189,198', edge_mm=3.0, edge_k=0.45, root_mm=0.8, root_k=0.45, phase=0.25, zmin=1.22)
for kv in sys.argv[5:]: k, v = kv.split('='); P[k] = v if k in ('blue', 'cream') else float(v)
Bc = np.array([float(v) for v in P['blue'].split(',')]); Wc = np.array([float(v) for v in P['cream'].split(',')])
SIn = np.load(SI, allow_pickle=True); S = np.load(CO, allow_pickle=True)
n0 = len(SIn['X']); X = S['X'].astype(float); SF = [list(map(int, f)) for f in S['SF']]; SUV = [np.array(u, float) for u in S['SUV']]
CF = [int(i) for i in S['collarF']]; cb, nR, K, nb = [int(v) for v in S['collar_grid']]
assert cb == n0 and all(min(SF[i]) >= n0 for i in CF)
g = GLB(C); ms = g.J['meshes']; mi = [i for i, m in enumerate(ms) if m['name'] == 'MaxShirt'][0]; pr = ms[mi]['primitives'][0]; A = pr['attributes']
GP = g.get(A['POSITION']).astype(float); GUV = g.get(A['TEXCOORD_0']).astype(float); GJ = g.get(A['JOINTS_0']).astype(int); GW = g.get(A['WEIGHTS_0']).astype(float)
if GW.max() > 1.5: GW /= 255.0 if GW.max() < 256 else 65535.0
# 1. drop Astra's collar faces
Fall = g.get(pr['indices']).reshape(-1, 3); keep = np.setdiff1d(np.arange(len(Fall)), SIn['astra_collar'])
ai = pr['indices']; full = g.get(ai).reshape(-1).copy(); Fk = Fall[keep].reshape(-1); full[:Fk.size] = Fk; full[Fk.size:] = 0
g.put(ai, full.reshape(-1, 1)); g.J['accessors'][ai]['count'] = int(Fk.size)
# 2. paint the collar patch into a copy of the shirt atlas
mat = g.J['materials'][pr['material']]; tix = mat['pbrMetallicRoughness']['baseColorTexture']['index']; im = g.J['images'][g.J['textures'][tix]['source']]
bv = g.J['bufferViews'][im['bufferView']]; o = bv.get('byteOffset', 0)
atlas = cv2.imdecode(np.frombuffer(bytes(g.bin[o:o + bv['byteLength']]), np.uint8), cv2.IMREAD_COLOR); N = atlas.shape[0]
px = lambda uv: np.stack([uv[:, 0] * N, (1 - uv[:, 1]) * N], 1)
cx0, cy0, cppm, cw, ch = S['collarUV']; xs_ = np.arange(int(cx0) - 4, min(int(cx0 + cw) + 4, N)); ys_ = np.arange(int(cy0) - 4, int(cy0 + ch) + 4)
XX, YY = np.meshgrid(xs_, ys_)
CV = X[cb:cb + nR * K].reshape(nR, K, 3)
dcol = np.concatenate([np.zeros((1, K)), np.cumsum(np.linalg.norm(np.diff(CV, axis=0), axis=2), axis=0)]); dcol = dcol - dcol[nb]; dv_ = dcol.ravel()
tq = []; tv = []
for fi in CF:
    f = SF[fi]; q = px(SUV[fi]); vv_ = dv_[np.array(f) - cb]
    for a, b, c_ in ((0, 1, 2), (0, 2, 3)) if len(f) == 4 else ((0, 1, 2),):
        tq.append(q[[a, b, c_]]); tv.append(vv_[[a, b, c_]][:, None])
fld, _ = raster_field(np.array(tq), np.array(tv), (N, N), pad=3)
dd = fld[YY, XX, 0]; okd = ~np.isnan(dd); dd = np.nan_to_num(dd)
t = np.where(dd >= 0, (dd / P['period'] + P['phase']) % 1.0, (dd / P['period']) % 1.0)
wgt = np.where(okd, np.clip((np.abs(t - 0.5) - 0.25) / 0.06 + 0.5, 0, 1), 0)[..., None]
out = atlas.copy(); out[YY, XX] = np.clip(wgt * Bc + (1 - wgt) * Wc, 0, 255).astype(np.uint8)
rl = np.clip(1 - np.abs(dd) / (P['root_mm'] * 1e-3), 0, 1) * okd * P['root_k']
out[YY, XX] = np.clip(out[YY, XX] * (1 - rl[..., None]), 0, 255).astype(np.uint8)
cm = np.zeros((N, N), np.uint8)
for fi in CF: cv2.fillConvexPoly(cm, np.round(px(SUV[fi]) * 4).astype(np.int32), 255, shift=2)
c0 = int(round(cx0)); cm[:, c0 - 24:c0] = cm[:, c0:c0 + 24][:, ::-1]
dt = cv2.distanceTransform(cm, cv2.DIST_L2, 5)[YY, XX]
sh = 1 - P['edge_k'] * np.clip(1 - dt / (P['edge_mm'] * 1e-3 * cppm), 0, 1)
out[YY, XX] = np.clip(out[YY, XX] * sh[..., None], 0, 255).astype(np.uint8)
# Astra's atlas carries baked shadow strokes of HER collar points on the front panels (wing shapes); the new collar lies elsewhere.
# Front panels have vertical texture stripes, so the unshadowed colour = a high percentile down the same texel column; texels
# of the shirt's upper front (3D: y > deshadow_y, front half) darker than that reference by > 8 grey levels take the reference.
if P.get('deshadow', 1) > 0:
    from scipy.ndimage import percentile_filter
    pos = np.full((N, N, 3), np.nan, np.float32)
    for f in Fall[SIn['main']]:
        q = px(UV[f]) if False else np.stack([GUV[f, 0] * N, GUV[f, 1] * N], 1)
        mm = np.zeros((N, N), np.uint8); cv2.fillConvexPoly(mm, np.round(q * 4).astype(np.int32), 1, shift=2)
        yy_, xx_ = np.nonzero(mm)
        if not len(yy_): continue
        Q2 = np.stack([q[1] - q[0], q[2] - q[0]], 1)
        if abs(np.linalg.det(Q2)) < 1e-6: continue
        Jm = np.stack([GP[f[1]] - GP[f[0]], GP[f[2]] - GP[f[0]]], 1) @ np.linalg.inv(Q2)
        pos[yy_, xx_] = GP[f[0]] + (np.stack([xx_ + 0.5, yy_ + 0.5], 1) - q[0]) @ Jm.T
    zone = (pos[..., 1] > P.get('deshadow_y', 1.205)) & (pos[..., 2] > -0.01) & (np.abs(pos[..., 0]) < 0.16)
    # thin dark strokes = black-hat (closing - image) with a kernel narrower than the stripes; inpaint them (Telea)
    gry = out.astype(float).mean(2).astype(np.uint8); kk = int(P.get('deshadow_k', 17))
    bh = cv2.morphologyEx(gry, cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kk, kk)))
    dark = zone & (bh > P.get('deshadow_t', 9))
    dark = cv2.dilate(dark.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & zone
    out = cv2.inpaint(out, dark.astype(np.uint8), 4, cv2.INPAINT_TELEA)
    print('DESHADOW texels', int(dark.sum()), 'zone', int(zone.sum()))
# cast shadow of the NEW leaf edge onto the shirt (replaces Astra's baked shadow of her collar points): shirt texels within
# shadow_mm (3D) of the leaf's free edge (outer row + both point edges) darken by up to shadow_k
if P.get('shadow_k', 0.3) > 0 and P.get('deshadow', 1) > 0:
    from scipy.spatial import cKDTree as _KD
    ed = np.vstack([CV[-1], CV[nb + 1:, 0], CV[nb + 1:, -1]]); ed = np.stack([ed[:, 0], ed[:, 2], -ed[:, 1]], 1)   # -> glTF
    edd = np.vstack([ed[i] + (ed[i + 1] - ed[i]) * t_ for i in range(len(ed) - 1) for t_ in np.linspace(0, 1, 6)
                     if np.linalg.norm(ed[i + 1] - ed[i]) < 0.03])
    ok_ = ~np.isnan(pos[..., 0]); yy_, xx_ = np.nonzero(ok_); dsh_, _ = _KD(edd).query(pos[yy_, xx_])
    sm_ = P.get('shadow_mm', 6) * 1e-3; f_ = 1 - P.get('shadow_k', 0.3) * np.clip(1 - dsh_ / sm_, 0, 1) ** 1.5
    out[yy_, xx_] = np.clip(out[yy_, xx_] * f_[:, None], 0, 255).astype(np.uint8); print('SHADOW texels', int((f_ < 0.99).sum()))
cv2.imwrite(OUT.replace('.glb', '_atlas.png'), out)
# 3. collar mesh: per (vertex, uv) corners, glTF coords, normals, weights from the neckline zone of the main shirt
key = {}; V = []; UV = []; F = []
for fi in CF:
    ids = []
    for vi, uu in zip(SF[fi], SUV[fi]):
        k = (vi, round(float(uu[0]), 6), round(float(uu[1]), 6))
        if k not in key: key[k] = len(V); V.append(X[vi]); UV.append((uu[0], 1 - uu[1]))
        ids.append(key[k])
    for tt in range(1, len(ids) - 1): F.append((ids[0], ids[tt], ids[tt + 1]))
V = np.array(V); F = np.array(F); UV = np.array(UV)
Vg = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1); Ng = trimesh.Trimesh(Vg, F, process=False).vertex_normals
mainv = np.unique(Fall[SIn['main']]); zone = mainv[GP[mainv, 1] > P['zmin']]
J4 = np.zeros((len(Vg), 4), int); W4 = np.zeros((len(Vg), 4))
from scipy.spatial import cKDTree
for sg in (1, -1):
    cand = zone[np.sign(GP[zone, 0]) == sg]; msk = (np.sign(Vg[:, 0]) == sg) | ((np.abs(Vg[:, 0]) < 1e-4) & (sg == 1))
    _, nn = cKDTree(GP[cand]).query(Vg[msk], k=4); w_ = np.zeros((msk.sum(), 0))
    jn = [g.J['nodes'][j]['name'] for j in g.J['skins'][0]['joints']]; NJ = len(jn)
    Wd = np.zeros((msk.sum(), NJ))
    for kk in range(4):
        for c in range(4): np.add.at(Wd, (np.arange(msk.sum()), GJ[cand[nn[:, kk]], c]), GW[cand[nn[:, kk]], c] / 4)
    ih, ineck = jn.index('Head'), jn.index('Neck'); Wd[:, ineck] += Wd[:, ih]; Wd[:, ih] = 0
    jj = np.argsort(-Wd, 1)[:, :4]; ww = np.take_along_axis(Wd, jj, 1); ww /= ww.sum(1, keepdims=True)
    J4[msk] = jj; W4[msk] = ww
tmp = OUT + '.tmp.glb'; g.save(tmp)
ok, png = cv2.imencode('.png', out, [cv2.IMWRITE_PNG_COMPRESSION, 7])
ga.append(tmp, OUT, [dict(name='MaxCollar', V=Vg, N=Ng, F=F, UV=UV, J=J4, W=W4, material_index=pr['material'])], images=[('max_shirt_xmm', png.tobytes())])
import os; os.remove(tmp)
h = GLB(OUT); h.J['materials'][pr['material']]['pbrMetallicRoughness']['baseColorTexture']['index'] = len(h.J['textures']) - 1; h.save(OUT)
print('XMM_INSERT', OUT, 'collar verts', len(Vg), 'tris', len(F), 'astra collar faces dropped', len(SIn['astra_collar']), 'shirt tris', len(keep))
