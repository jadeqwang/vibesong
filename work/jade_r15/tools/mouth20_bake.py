# mouth20_bake.py TAG : r20 open mouths, texture side (build stage, after the other texture steps, before apply_fit). The lips' inner half is never seen in the
# closed-mouth drawings, so its texels were pale filler: a pale ragged ring around every open mouth. Bake the drawn lips of head_front_sing / head_front_surprised
# into the lip-zone texels that those views SEE and the neutral front view does NOT (neutral front stays as it was); colours matched to the existing texture by
# a per-channel gain measured on texels both views see. Edits build/TAG_tex_final.png (backup TAG_tex_final_prebake.png). Debug log/mouth20_bake_TAG.jpg
import sys, os, json, shutil
sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from r15lib import *
from fitlib import defreckle
sys.path.insert(0, f'{W15}/metric'); from refprep import masks as _cm
TAG = sys.argv[1]; tp = f'{W15}/build/{TAG}_tex_final.png'; bk = tp.replace('.png', '_prebake.png'); shutil.copy(tp, bk)
tex = cv2.imread(tp).astype(np.float32); H, W = tex.shape[:2]
b = np.load(f'{W15}/build/r13d_base.npz', allow_pickle=True); st = np.load(f'{W15}/build/{TAG}_fit.npz'); xk = np.load(f'{W15}/build/{TAG}_xkeys.npz'); ap = np.load(f'{W15}/build/{TAG}_apply.npz')
tri = b['Body/tri']; tm = b['Body/tri_mat']; mats = [str(m) for m in b['Body/mats']]; skin_t = np.isin(tm, [mats.index('MH_Skin'), mats.index('MH_Face')]); inner_t = tm == mats.index('MH_Inner')
Vb = st['Vb'].astype(np.float64); N = len(Vb); uvt = ap['buv'][b['Body/tri_loop']]   # T,3,2
E = np.concatenate([tri[skin_t][:, [0, 1]], tri[skin_t][:, [1, 2]], tri[skin_t][:, [2, 0]]]); E = np.concatenate([E, E[:, ::-1]])
lipm = (b['Body/w_lips'] > 0.3).astype(np.float64)
for _ in range(2):
    acc = np.zeros(N); np.maximum.at(acc, E[:, 0], lipm[E[:, 1]]); lipm = np.maximum(lipm, acc)
zone_v = (Vb[:, 2] > 0.02) & (Vb[:, 1] > 1.30) & (Vb[:, 1] < 1.50) & (np.abs(Vb[:, 0]) < 0.07)
vis_t = np.nonzero((skin_t | inner_t) & zone_v[tri].all(1))[0]; lip_t = np.nonzero(skin_t & (lipm[tri] > 0).all(1) & zone_v[tri].all(1))[0]
SS = 4; HW = 170
def idbuf(V, cam, org):
    p = (project(T(V.astype(np.float32)), cam, 1024)[1].cpu().numpy().astype(np.float64) - org) * SS; buf = np.zeros((2 * HW * SS, 2 * HW * SS), np.int32); t3 = tri[vis_t]
    a_, b_, c_ = p[t3[:, 0]], p[t3[:, 1]], p[t3[:, 2]]; sa = (b_[:, 0] - a_[:, 0]) * (c_[:, 1] - a_[:, 1]) - (b_[:, 1] - a_[:, 1]) * (c_[:, 0] - a_[:, 0])
    front = sa * np.sign(np.median(sa[skin_t[vis_t]])) > 0
    for i in np.argsort(V[t3][:, :, 2].mean(1)):
        if front[i]: cv2.fillConvexPoly(buf, np.round(p[t3[i]]).astype(np.int32), int(vis_t[i]) + 1)
    return buf, p
nshot = {s['name']: s for s in json.load(open(f'{W15}/build/{TAG}_shots.json'))}['head_front']; xshots = {s['name']: s for s in json.load(open(f'{W15}/build/{TAG}_expr_shots.json'))}
ctr = project(T(np.array([[0.0, 1.40, 0.10]], np.float32)), shot_to_cam(nshot), 1024)[1].cpu().numpy()[0]; nbuf, pn = idbuf(Vb, shot_to_cam(nshot), ctr - HW)
acc = np.zeros((H, W, 3), np.float32); wacc = np.zeros((H, W), np.float32); unseen = np.zeros((H, W), bool); both_t = []; both_d = []
for xn, view in (('x_sing', 'head_front_sing'), ('x_surprised', 'head_front_surprised')):
    cam = shot_to_cam(xshots[view]); org = project(T(np.array([[0.0, 1.395, 0.10]], np.float32)), cam, 1024)[1].cpu().numpy()[0] - HW
    sbuf, ps = idbuf(Vb + xk[xn], cam, org); raw = cv2.imread(f'{R2}/{view}.png'); ref = defreckle(raw, _cm(raw))[0].astype(np.float32)
    for t in lip_t:
        uv = uvt[t] * [W, H]; uv[:, 1] = H - uv[:, 1]; x0, y0 = np.floor(uv.min(0)).astype(int) - 1; x1, y1 = np.ceil(uv.max(0)).astype(int) + 1
        if (x1 - x0) * (y1 - y0) > 40000 or x0 < 0 or y0 < 0 or x1 >= W or y1 >= H: continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5); M = np.array([[uv[0, 0] - uv[2, 0], uv[1, 0] - uv[2, 0]], [uv[0, 1] - uv[2, 1], uv[1, 1] - uv[2, 1]]])
        if abs(np.linalg.det(M)) < 1e-9: continue
        w01 = np.linalg.solve(M, np.stack([gx.ravel() - uv[2, 0], gy.ravel() - uv[2, 1]])); w = np.stack([w01[0], w01[1], 1 - w01[0] - w01[1]], 1); ins = (w > -0.02).all(1)
        if not ins.any(): continue
        w = w[ins]; ty = (gy.ravel()[ins]).astype(int); tx = (gx.ravel()[ins]).astype(int)
        qs = w @ ps[tri[t]]; qn = w @ pn[tri[t]]; ok = lambda q: (q >= 0).all(1) & (q < 2 * HW * SS - 1).all(1)
        vs = np.zeros(len(w), bool); m = ok(qs); vs[m] = sbuf[qs[m, 1].astype(int), qs[m, 0].astype(int)] == t + 1
        vn = np.zeros(len(w), bool); m = ok(qn); vn[m] = nbuf[qn[m, 1].astype(int), qn[m, 0].astype(int)] == t + 1
        vs[:] = vs.mean() > 0.3; vn[:] = vn.mean() > 0.3   # per-TRIANGLE decision: the per-texel id test is noisy at triangle edges (speckle on the visible lips)
        px = qs / SS + org; col = ref[np.clip(px[:, 1].round().astype(int), 0, 1023), np.clip(px[:, 0].round().astype(int), 0, 1023)]
        k = vs & vn; both_t.append(tex[ty[k], tx[k]]); both_d.append(col[k])
        unseen[ty[~vn], tx[~vn]] = True
        k = vs & ~vn; np.add.at(acc, (ty[k], tx[k]), col[k]); np.add.at(wacc, (ty[k], tx[k]), 1.0)
bt = np.concatenate(both_t); bd = np.concatenate(both_d); gain = np.median(bt, 0) / np.maximum(np.median(bd, 0), 1.0) if len(bt) > 200 else np.ones(3)
m0 = wacc > 0; out = tex.copy(); col0 = np.zeros_like(tex); col0[m0] = acc[m0] / wacc[m0][:, None] * gain
# dense fill: the id-buffer test only hits scattered texels; every lip texel the neutral front does not see takes the normalised blur of the baked colours near it
SG = float(os.environ.get('BAKESIG', 3.0)); wf = cv2.GaussianBlur(m0.astype(np.float32), (0, 0), SG); cf = cv2.GaussianBlur(col0, (0, 0), SG) / np.maximum(wf, 1e-5)[..., None]
m = unseen & (wf > 0.04); a_ = np.clip((wf - 0.04) / 0.15, 0, 1)[..., None]; out = np.where(m[..., None], tex * (1 - a_) + cf * a_, tex)
cv2.imwrite(tp, out.clip(0, 255).astype(np.uint8)); ys, xs = np.nonzero(m)
print(f'MOUTH20BAKE {TAG} texels painted {int(m.sum())} lip tris {len(lip_t)} gain BGR {np.round(gain, 3)} shared texels {len(bt)}')
if len(ys): cv2.imwrite(f'{W15}/log/mouth20_bake_{TAG}.jpg', np.hstack([tex[ys.min() - 20:ys.max() + 20, xs.min() - 20:xs.max() + 20], out[ys.min() - 20:ys.max() + 20, xs.min() - 20:xs.max() + 20]]).clip(0, 255).astype(np.uint8))
