# iriswarp23.py TAG [views=head_q34_l,head_q34_r] [r1=1.25] [r2=2.0] [amt=1] [grow=1.0] [ell=1] : r22 eyes (Jade). VIEW-DEPENDENT IRIS WARP for the eyeball (anime-eye shader trick).
# Why: the eyeball texture is the clean FRONT eye; turned to the 3/4 cameras its iris is foreshortened (narrower, and its centre sits elsewhere) while the 3/4 drawings
# show a ROUND iris. The 3/4 eye cards carry the drawn rim band, so the drawn iris rim stuck out beside the eyeball's iris (black crescent / blob on the sclera).
# What: per 3/4 view a uv-offset map for the eyeball: texel uv -> uv' such that the eyeball, seen from that view at its solved gaze, shows the drawn limbus circle of THAT
# drawing (centre + radius found by eyelib20.drawn_iris), i.e. uv' = frontuv(cF + rF * (px_view(uv) - c_view) / r_view). Full inside r1 limbus radii, fading to none at r2.
# The iris still lives on the eyeball (it moves with the gaze); paint_eye.gdshader scales the offset by camera yaw (0 at the front, 1 at the drawing's yaw, held beyond).
# Writes build/TAG_eyewarp.png (RGBA8 1024x512: RG = offset for the first view, BA = second; value = 0.5 + offset / (2 * SCALE)) and look keys
# painteye.{warp_tex, warp_amount, warp_scale, warp_yaw_a, warp_yaw_b} into build/TAG_look.json. Debug log/iriswarp23_TAG.jpg. Needs E21_PIV like every tool that poses the eyes.
import sys, os, json; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
import nvdiffrast.torch as dr, eyelib20, eyelib23
TAG = sys.argv[1]; A = dict(a.split('=') for a in sys.argv[2:] if '=' in a); VW = A.get('views', 'head_q34_l,head_q34_r').split(','); R1 = float(A.get('r1', 1.25)); R2 = float(A.get('r2', 2.0)); AMT = float(A.get('amt', 1.0))
st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); S = Scene(f'{W15}/build/r13d_base.npz'); HT, WT = 512, 1024; Z = 4; SCALE = 0.1
etr = S.etri.long(); nE = len(etr); euv = S.euv.reshape(nE, 3, 2); side = S.eye_side > 0.5
def cam_of(v):
    p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; return dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt), B, float(p[0])
def uvspace(Ve, B):
    """per eye-texture texel: 3D point on the eyeball, facing towards camera basis B, covered mask (outermost layer wins, as eyeauth20)"""
    ecen = torch.stack([Ve[side].mean(0), Ve[~side].mean(0)]); cen = torch.where(side[:, None], ecen[0][None], ecen[1][None]); rad = (Ve - cen).norm(dim=1); rmax = float(rad.max())
    cl = torch.cat([euv.reshape(-1, 2) * 2 - 1, (1 - rad[etr].reshape(-1, 1) / rmax) * 0.9, torch.ones(nE * 3, 1, device=DEV)], 1); ti = torch.arange(nE * 3, device=DEV).reshape(-1, 3).int()
    rast, _ = dr.rasterize(ctx(), cl[None], ti, (HT, WT)); cov = (rast[0, ..., 3] > 0); P, _ = dr.interpolate(Ve[etr].reshape(-1, 3).contiguous()[None], rast, ti); C, _ = dr.interpolate(cen[etr].reshape(-1, 3).contiguous()[None], rast, ti)
    sd, _ = dr.interpolate(side[etr].reshape(-1, 1).float().contiguous()[None], rast, ti)
    return P[0], (F.normalize(P[0] - C[0], dim=-1) @ B[2]), cov, sd[0, ..., 0] > 0.5
# front: screen px -> eye uv (per eye, rasterised in the front camera at Z x 1024), and the drawn front limbus
vF = 'head_front'; camF, BF, _ = cam_of(vF); VeF = S.eyes(T(st['ec']), T(st['es']), T(st['gaze_' + vF])); rawF = target(vF)['raw']; DIF = eyelib20.drawn_iris(rawF, np.load(f'{W15}/metric/ref/{vF}_mp.npy'))
def screen_uv(Ve, cam, B):
    clip, pix, _ = project(Ve, cam, 1024); c = clip.clone(); c[:, 1] = -c[:, 1]; fn = torch.cross(Ve[etr[:, 1]] - Ve[etr[:, 0]], Ve[etr[:, 2]] - Ve[etr[:, 0]], dim=1); ft = (fn @ B[2]) > 0
    rast, _ = dr.rasterize(ctx(), c[None], etr[ft].int().contiguous(), (1024 * Z, 1024 * Z)); uvm, _ = dr.interpolate(euv[ft].reshape(-1, 2).contiguous()[None], rast, torch.arange(int(ft.sum()) * 3, device=DEV).reshape(-1, 3).int())
    return uvm[0].cpu().numpy(), (rast[0, ..., 3] > 0).cpu().numpy(), pix
uvF, okF, pixF = screen_uv(VeF, camF, BF)
_p = pixF.cpu().numpy(); _vu = np.zeros((len(_p), 2), np.float32); _vu[etr.cpu().numpy().reshape(-1)] = euv.reshape(-1, 2).cpu().numpy(); _i = [i for i in range(len(_p)) if okF[int(_p[i, 1] * Z), int(_p[i, 0] * Z)]][:400]
print('IRISWARP23 selfcheck front px->uv err (median, should be ~0 for visible verts):', float(np.median([np.abs(uvF[int((_p[i, 1] + 0.5) * Z - 0.5), int((_p[i, 0] + 0.5) * Z - 0.5)] - _vu[i]).max() for i in _i])))
# which drawn front iris belongs to which eye side: nearest projected eye centroid
def eye_of(DI, pix):
    cs = [pix[side].mean(0).cpu().numpy()[:2], pix[~side].mean(0).cpu().numpy()[:2]]   # [side True, side False]
    return [int(np.argmin([np.hypot(d[0] - c[0], d[1] - c[1]) for d in DI])) for c in cs]
def ellipse(raw, c):
    """axis-aligned limbus ellipse (cx, cy, rx, ry) refined from the circle c: the far eye of a 3/4 drawing is drawn narrower than tall. Score = dark-inside / bright-outside step
    along the ellipse (sclera AND lower-lid skin border count), searched over cx, rx, cy, ry near the circle."""
    L = cv2.GaussianBlur(raw.astype(np.float32) @ np.array([0.114, 0.587, 0.299], np.float32), (0, 0), 1.0); th = np.linspace(0, 2 * np.pi, 180, endpoint=False); ct, sn = np.cos(th), np.sin(th)
    smp = lambda X, Y: cv2.remap(L, X.astype(np.float32)[None], Y.astype(np.float32)[None], cv2.INTER_LINEAR)[0]; best = (-1, None)
    for rx in np.arange(c[2] - 3, c[2] + 3.01, 0.5):
        for ry in np.arange(c[2] - 2, c[2] + 6.01, 0.5):
            for dx in np.arange(-3, 3.01, 0.5):
                for dy in np.arange(-5, 5.01, 0.5):
                    cx, cy = c[0] + dx, c[1] + dy; lo = smp(cx + (rx + 2.5) * ct, cy + (ry + 2.5) * sn); li = smp(cx + (rx - 2.5) * ct, cy + (ry - 2.5) * sn); s = float((np.clip(lo - li, 0, 90) * (lo > 130)).sum())
                    if s > best[0]: best = (s, (cx, cy, rx, ry))
    return best[1]
ELL = A.get('ell', '1') == '1'; GROW = float(A.get('grow', 1.0))   # grow > 1: the eyeball iris a little larger than drawn (it is seen through the card's limbus hole, E23_IRISCARD)
iF = eye_of(DIF, pixF); out = np.full((HT, WT, 4), 0.5, np.float32); look = {}; dbg = []; yaws = []; ells = []; pxs = {}; fcs = {}
yy, xx = np.mgrid[0:HT, 0:WT]; uv0 = np.stack([(xx + 0.5) / WT, (yy + 0.5) / HT], -1).astype(np.float32)   # rasteriser row 0 = v 0
for k, v in enumerate(VW[:2]):
    cam, B, yaw = cam_of(v); Ve = S.eyes(T(st['ec']), T(st['es']), T(st['gaze_' + v])); raw = target(v)['raw']; _lm = np.load(f'{W15}/metric/ref/{v}_mp.npy'); DI = eyelib20.drawn_iris(raw, _lm); DE = eyelib23.drawn_ellipse(raw, _lm)
    _, _, pixV = screen_uv(Ve, cam, B); iV = eye_of(DI, pixV); P, facing, cov, sd = uvspace(Ve, B); _, px, _ = project(P.reshape(-1, 3), cam, 1024); px = px.cpu().numpy().reshape(HT, WT, -1)[..., :2]
    facing = facing.cpu().numpy(); cov = cov.cpu().numpy(); sd = sd.cpu().numpy(); off = np.zeros((HT, WT, 2), np.float32)
    for e, m in enumerate((sd, ~sd)):   # e = 0: side True
        cF = np.array(DIF[iF[e]][:2]); rF = DIF[iF[e]][2]; el = DE[iV[e]] if ELL else (*DI[iV[e]], DI[iV[e]][2]); cV = np.array(el[:2]); rV = np.array(el[2:4]); ells.append((v, e, el, cF, rF))
        if os.environ.get('E24_ELL'):   # r23 eyes: residual top-up on the tilted iris plane (tools/eyecap24.py): front and view limbus = dark-iris boundary ellipses (tools/eyelimb24.py); horizontal scale + shift and vertical shift only (the top of the iris is under the lid: ry is not trusted, the bottom edge is)
            import eyelimb24; _EF = eyelimb24.limbus(rawF, np.load(f'{W15}/metric/ref/{vF}_mp.npy'))[iF[e]]; _EV = eyelimb24.limbus(raw, _lm)[iV[e]]
            cF = np.array(_EF[:2]); rF = np.array(_EF[2:4]); el = (_EV[0], _EV[1] + _EV[3] - _EF[3], _EV[2], _EF[3]); cV = np.array(el[:2]); rV = np.array(el[2:4]); ells[-1] = (v, e, el, cF, float(rF[0]))
        q = (px - cV) / (rV * GROW); rq = np.linalg.norm(q, axis=-1); tgt = cF + rF * q   # front-drawing pixel the 3/4 drawing shows here
        mx = ((tgt[..., 0] + 0.5) * Z - 0.5).astype(np.float32); my = ((tgt[..., 1] + 0.5) * Z - 0.5).astype(np.float32)
        u2 = cv2.remap(uvF, mx, my, cv2.INTER_LINEAR); ok2 = cv2.remap(cv2.erode(okF.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(np.float32), mx, my, cv2.INTER_LINEAR)
        w = np.clip((R2 - rq) / (R2 - R1), 0, 1); w = w * w * (3 - 2 * w) * (ok2 > 0.99) * np.clip((facing - 0.05) / 0.15, 0, 1) * (m & cov)
        w = cv2.GaussianBlur(w.astype(np.float32), (0, 0), 2.0)
        off += (u2 - uv0) * w[..., None] * AMT
        # report: where the eyeball's own (unwarped) limbus lands in this view
        sel = (m & cov) & (facing > 0.1); mag = np.linalg.norm(off[sel], axis=-1)
        print(f'IRISWARP23 {TAG} {v} eye{e}: drawn limbus {np.round(cV, 1)} rx ry {np.round(rV, 1)} circle r {DI[iV[e]][2]:.1f} (front r {np.round(rF, 1)}); offset uv max {mag.max():.4f} mean-in-iris {np.linalg.norm(off[sel & (rq < 1)], axis=-1).mean():.4f}', flush=True)
    pxs[v] = px; fcs[v] = (facing > 0.05) & cov
    off = cv2.GaussianBlur(off, (0, 0), 1.0); print('IRISWARP23 clip', float(np.abs(off).max()), 'of', SCALE)
    out[..., 2 * k:2 * k + 2] = 0.5 + np.clip(off / (2 * SCALE), -0.5, 0.5); yaws.append(float(np.degrees(yaw)))
# file: row 0 = top (v = 1 - y), as the eye texture (eyeauth20 flips the same way); channels R,G = view a (du, dv), B,A = view b
o8 = np.round(out[::-1] * 255).astype(np.uint8); cv2.imwrite(f'{W15}/build/{TAG}_eyewarp.png', cv2.cvtColor(o8, cv2.COLOR_RGBA2BGRA))
lk = json.load(open(f'{W15}/build/{TAG}_look.json')); lk['painteye'] = dict(warp_tex=f'{W15}/build/{TAG}_eyewarp.png', warp_amount=1.0, warp_scale=SCALE, warp_yaw_a=yaws[0], warp_yaw_b=yaws[1] if len(yaws) > 1 else -yaws[0])
json.dump(lk, open(f'{W15}/build/{TAG}_look.json', 'w'), indent=1)
# debug: the warped eye texture per view (what the shader samples at full weight)
et = cv2.imread(f'{W15}/build/{TAG}_etex_final.png'); Hh, Ww = et.shape[:2]; rows = [cv2.resize(et, (1024, 512))]
for k in range(len(VW[:2])):
    o = cv2.resize((out[::-1][..., 2 * k:2 * k + 2] - 0.5) * 2 * SCALE, (Ww, Hh)); gy, gx = np.mgrid[0:Hh, 0:Ww].astype(np.float32)
    rows.append(cv2.resize(cv2.remap(et, gx + o[..., 0] * Ww, gy - o[..., 1] * Hh, cv2.INTER_LINEAR), (1024, 512)))
cv2.imwrite(f'{W15}/log/iriswarp23_{TAG}.jpg', np.vstack(rows))
# forward check without Godot: splat every eye texel (warped colour) to its screen pixel in the view, next to the drawing with the fitted ellipse
chk = []
for k, v in enumerate(VW[:2]):
    o = (out[..., 2 * k:2 * k + 2] - 0.5) * 2 * SCALE; raw = target(v)['raw']; etf = cv2.resize(et[::-1], (WT, HT)).astype(np.float32); gy, gx = np.mgrid[0:HT, 0:WT].astype(np.float32)
    for nm, colr in (('plain', etf), ('warp', cv2.remap(etf, gx + o[..., 0] * WT, gy + o[..., 1] * HT, cv2.INTER_LINEAR))):
        im = np.zeros((1024 * 4, 1024 * 4, 3), np.uint8); m = fcs[v]; X = np.clip((pxs[v][..., 0][m] * 4).astype(int), 0, 4095); Y = np.clip((pxs[v][..., 1][m] * 4).astype(int), 0, 4095)
        for d_ in ((0, 0), (0, 1), (1, 0), (1, 1), (2, 0), (0, 2), (2, 2), (1, 2), (2, 1)): im[np.clip(Y + d_[1], 0, 4095), np.clip(X + d_[0], 0, 4095)] = colr[m].astype(np.uint8)
        for (v_, e_, el, cF, rF) in ells:
            if v_ != v: continue
            x0 = int(el[0] - 64); y0 = int(el[1] - 64); a = cv2.resize(raw[y0:y0 + 128, x0:x0 + 128], (512, 512), interpolation=cv2.INTER_CUBIC); b = im[y0 * 4:y0 * 4 + 512, x0 * 4:x0 * 4 + 512].copy()
            for q_ in (a, b): cv2.ellipse(q_, (int((el[0] - x0) * 4), int((el[1] - y0) * 4)), (int(el[2] * 4), int(el[3] * 4)), 0, 0, 360, (0, 255, 0), 1)
            chk.append(np.hstack([a, b]))
cv2.imwrite(f'{W15}/log/iriswarp23_{TAG}_chk.jpg', np.vstack([np.hstack(chk[i:i + 2]) for i in range(0, len(chk), 2)])); print('IRISWARP23', TAG, 'done; yaws', np.round(yaws, 1), 'look painteye', lk['painteye'])
