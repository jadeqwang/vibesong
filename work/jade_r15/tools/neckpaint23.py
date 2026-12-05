# neckpaint23.py solve SRC [k=v] | apply TAG [k=v] : r22 skin. The view-gated neck shadow (paint_skin.gdshader neck_*, mask = 1 - alpha of the skin texture, written by
# skinclean.py neckgate=.. as build/TAG_neckmask.png) was an AUTHORED occlusion field: orange lit neck sides, a lighter shelf under the chin (the 'chin crease'), flat tone.
# Like earpaint22 for the ears, the drawn tone is transferred at low frequency, but into the SHADER MASK (not the albedo: the profile drawings draw the neck lit):
#   solve SRC : per view (front, both 3/4, 3/4 high / low) L = log(lowpass(drawing) / lowpass(Godot render metric/out/SRC/VIEW.png)) in LINEAR light, image space, skin pixels
#               of both; sampled per neck / jaw-underside texel through the fit camera (visible + facing). With g_v = the shader's yaw gate of that view, the darkening the view
#               wants is D_v = g_v * mask * rgb - L_v. New rgb = weighted mean direction of D (rgb=0 keeps the look's), new mask = least squares over the views of
#               g_v * mask * rgb = D_v, clamped 0..1, blurred in uv, unseen texels filled from seen ones. Frozen file S23_NECKMASK (default build/neck23_mask.npz) holds
#               mask (uint8), zone weight, rgb, yaw0/yaw1. Re-run on a build that applied it = one more refinement pass. 'fresh' = start from SRC's own mask.
#   apply TAG : texture step AFTER skinclean (which writes TAG_neckmask.png + look keys) and BEFORE neckalpha21: zone texels of the mask take the frozen mask, texels outside
#               (body swatch, border pad) are rescaled so their darkening stays the same under the new rgb; look keys neck_r/g/b/yaw0/yaw1 rewritten. Valid while the
#               face-island uvs of the neck stay (they do: neckfair21 moves vertices only).
# k=v: sig=4 uvblur=5 yaw0=8 yaw1=32 rgb=1 damp=1.0 amt=1.0 views=head_front,head_q34_l,head_q34_r,head_q34_high,head_q34_low zlo=0.0 (min zone weight)
import sys, os, json; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
import geoclean
import nvdiffrast.torch as dr
MODE, TAG = sys.argv[1], sys.argv[2]; A_ = dict(a.split('=') for a in sys.argv[3:] if '=' in a); fa = lambda k, d: float(A_.get(k, d)); GP = os.environ.get('S23_NECKMASK', f'{W15}/build/neck23_mask.npz')
RR = '/home/jade/Documents/vibesong/assets/concepts/jade_turn_r2'; pm = f'{W15}/build/{TAG}_neckmask.png'; pl = f'{W15}/build/{TAG}_look.json'
if MODE == 'apply':
    g = np.load(GP); mk = 1 - cv2.imread(pm, 0).astype(np.float32) / 255; look = json.load(open(pl)); P = look['paint']; old = np.array([P['neck_r'], P['neck_g'], P['neck_b']]) * P.get('neck_amount', 1.0)
    new = g['rgb'].astype(np.float64) * fa('amt', 1.0); z = g['zone'].astype(np.float32) / 255; k = float(old @ new / (new @ new)); out = np.clip(mk * k, 0, 1) * (1 - z) + (g['mask'].astype(np.float32) / 255) * z
    if 'alb' in g.files and fa('alb', 1.0) > 0:   # albedo part (front-facing neck texels only): linear-light gain exp(-a), alpha kept
        pt = f'{W15}/build/{TAG}_tex_final.png'; tex = cv2.imread(pt, cv2.IMREAD_UNCHANGED); x = tex[..., :3].astype(np.float32) / 255; ln_ = np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4) * np.exp(-g['alb'].astype(np.float32) * fa('alb', 1.0))
        tex[..., :3] = (255 * np.where(ln_ <= 0.0031308, ln_ * 12.92, 1.055 * np.clip(ln_, 1e-6, None) ** (1 / 2.4) - 0.055)).clip(0, 255).round().astype(np.uint8); cv2.imwrite(pt, tex); print('NECKPAINT23 apply', TAG, 'albedo log gain |a| p50/p95', np.percentile(np.abs(g['alb'][z > 0.5]), [50, 95]).round(3), flush=True)
    cv2.imwrite(pm, (255 * (1 - out)).round().astype(np.uint8)); P.update(neck_amount=1.0, neck_r=round(float(new[0]), 4), neck_g=round(float(new[1]), 4), neck_b=round(float(new[2]), 4), neck_yaw0=float(g['yaw'][0]), neck_yaw1=float(g['yaw'][1])); json.dump(look, open(pl, 'w'), indent=1)
    print('NECKPAINT23 apply', TAG, 'zone texels', int((z > 0.5).sum()), 'mask p5/50/95', np.percentile(out[z > 0.5], [5, 50, 95]).round(2), 'rgb', new.round(3).tolist(), 'yaw', g['yaw'].tolist(), 'outside rescale %.3f' % k, flush=True); sys.exit()
st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); S = Scene(f'{W15}/build/r13d_base.npz'); b = S.D['Body']; Vb = T(st['Vb']); tri = S.btri.long(); nT = len(tri); skin_t = S.tri_inner < 0.5; nrm = vnormals(Vb, S.ntri)
_V0, _tri, _A, _N, _sk = geoclean.topo(); deg = np.maximum(np.asarray(_A.sum(1)).ravel(), 1); Vn = Vb.cpu().numpy(); nn = nrm.cpu().numpy(); _tongue = geoclean.zone_tongue(_V0, _N, _A)
def sstep(a, b_, x): tt = np.clip((x - a) / (b_ - a), 0, 1); return tt * tt * (3 - 2 * tt)
wz = np.maximum(sstep(1.380, 1.372, Vn[:, 1]) * sstep(0.050, 0.036, Vn[:, 2]), sstep(-0.45, -0.75, nn[:, 1]) * (Vn[:, 1] < 1.40) * (Vn[:, 2] < 0.092)) * (Vn[:, 1] > 1.20) * ~_tongue   # = skinclean's neck / underside zone
for _ in range(int(fa('grow', 2))): wz = np.maximum(wz, 0.5 * wz + 0.5 * (_A @ wz) / deg) * ~_tongue
mk0 = cv2.imread(pm, 0); H, W = mk0.shape; look = json.load(open(pl)); P = look['paint']; rgb0 = np.array([P['neck_r'], P['neck_g'], P['neck_b']]) * P.get('neck_amount', 1.0); y0_, y1_ = P['neck_yaw0'], P['neck_yaw1']
nzm = np.zeros(nT, bool); nzm[nose_zone_tris(b)] = True; llm = np.zeros(nT, bool); llm[lip_line_tris(b)] = True
sph = S.cls['face'] & ~S.cls['ear'] & ~nzm & ~llm & (skin_t.cpu().numpy()) & (wz[tri.cpu().numpy()].max(1) > 0)
sel = torch.nonzero(T(sph, torch.bool))[:, 0]; cuv = S.buv.reshape(nT, 3, 2)[sel].reshape(-1, 2)
rad = (Vb - T([0.0, YC, AXZ])).norm(dim=1)[tri[sel]].reshape(-1, 1); cl = torch.cat([cuv * 2 - 1, (0.9 - rad * 4.0).clamp(-0.95, 0.95), torch.ones_like(cuv[:, :1])], 1)
ti = torch.arange(len(sel) * 3, device=DEV).reshape(-1, 3).int(); r2, _ = dr.rasterize(ctx(), cl[None], ti, (H, W)); covt = r2[0, ..., 3] > 0
itp = lambda f: dr.interpolate(T(f.astype(np.float32))[tri[sel]].reshape(-1, f.shape[-1]).contiguous()[None], r2, ti)[0][0][covt]
Pt = itp(Vn); Nt = F.normalize(itp(nn), dim=-1); Wt = itp(wz[:, None])[:, 0]
cn = np.flipud(covt.cpu().numpy()).copy(); mkc = torch.flip(T(1 - mk0.astype(np.float32) / 255), [0])[covt]   # current mask per covered texel (raster rows are v-up)
lin = lambda x: np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)
def fcam(v):
    p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); return dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]), B
def gate(B, a, b_):
    yaw = float(torch.rad2deg(torch.atan2(B[2][0].abs(), B[2][2]))); t = min(max((yaw - a) / (b_ - a), 0), 1); return 1 - t * t * (3 - 2 * t), yaw
SIG = fa('sig', 4.0); NY0, NY1 = fa('yaw0', y0_), fa('yaw1', y1_); obs = []
for v in A_.get('views', 'head_front,head_q34_l,head_q34_r,head_q34_high,head_q34_low').split(','):
    cam, B = fcam(v); R = 2048; clip, pix, _ = project(Vb, cam, 1024); c_ = clip.clone(); c_[:, 1] = -c_[:, 1]
    fnz = (torch.cross(Vb[tri[:, 1]] - Vb[tri[:, 0]], Vb[tri[:, 2]] - Vb[tri[:, 0]], dim=1) @ B.T)[:, 2]; t2 = tri[(fnz > 0) & skin_t].int()
    rast, _ = dr.rasterize(ctx(), c_[None], t2, (R, R)); zb, _ = dr.interpolate(clip[:, 2:3].contiguous()[None], rast, t2); zb = torch.where(rast[0, ..., 3] > 0, zb[0, ..., 0], torch.full_like(zb[0, ..., 0], 9.0))
    cp, pp, _ = project(Pt, cam, 1024); xi = (pp[:, 0] * R / 1024).long().clamp(0, R - 1); yi = (pp[:, 1] * R / 1024).long().clamp(0, R - 1)
    zn = torch.stack([zb[(yi + dy).clamp(0, R - 1), (xi + dx).clamp(0, R - 1)] for dy in (-1, 0, 1) for dx in (-1, 0, 1)])
    vis = ((cp[:, 2][None] - zn).abs().min(0).values < 0.004 * float((clip[:, 2].max() - clip[:, 2].min())))
    ref = cv2.imread(f'{RR}/{v}.png').astype(np.float32); ren = cv2.imread(f'{W15}/metric/out/{TAG}/{v}.png').astype(np.float32)
    if ref.shape[0] != 1024: ref = cv2.resize(ref, (1024, 1024), interpolation=cv2.INTER_AREA)
    sk = np.load(f'{W15}/metric/ref/{v}_masks.npz')['skin'].astype(np.uint8); ok_ref = cv2.erode(sk, np.ones((3, 3), np.uint8)) * (ref.sum(2) > 200); ok_ren = (ren.sum(2) > 200) & (ren[..., 2] > ren[..., 0] * 1.15)
    ok_ren = cv2.erode(ok_ren.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32); ok_ref = ok_ref.astype(np.float32)
    lp = lambda im, m: cv2.GaussianBlur(im * m[..., None], (0, 0), SIG) / np.maximum(cv2.GaussianBlur(m, (0, 0), SIG), 1e-3)[..., None]
    L = np.log((lp(lin(ref / 255), ok_ref) + 0.004) / (lp(lin(ren / 255), ok_ren) + 0.004)); conf = np.minimum(cv2.GaussianBlur(ok_ref, (0, 0), SIG), cv2.GaussianBlur(ok_ren, (0, 0), SIG)); conf = np.clip((conf - 0.35) / 0.4, 0, 1)
    gt = torch.nn.functional.grid_sample(T(np.dstack([L, conf]).astype(np.float32)).permute(2, 0, 1)[None], (pp / 1024 * 2 - 1)[None, None], align_corners=False)[0, :, 0].T
    w = vis.float() * (Nt @ B[2]).clamp(min=0) ** fa('fpow', 1.0) * gt[:, 3]; g_old, yaw = gate(B, y0_, y1_); g_new, _ = gate(B, NY0, NY1)
    D = g_old * mkc[:, None] * T(rgb0)[None] - gt[:, [2, 1, 0]]   # BGR image -> rgb; darkening this view wants, total
    obs.append((v, w, D, g_new)); print('NECKPAINT23 view', v, 'yaw %.1f gate old %.2f new %.2f' % (yaw, g_old, g_new), 'texels', int((w > 0.05).sum()), 'mean wanted log darkening rgb', ((w[:, None] * D).sum(0) / w.sum()).cpu().numpy().round(3).tolist(), flush=True)
if fa('rgb', 1) > 0:   # one chroma for the whole shadow: the weighted mean of what the views want where they want a clear shadow, scaled so the mask tops out near 1
    num = sum(((w * (g > 0.5))[:, None] * D.clamp(min=0)).sum(0) for _, w, D, g in obs); rgb = (num / num.norm()).cpu().numpy().astype(np.float64)
    proj = torch.cat([(D @ T(rgb.astype(np.float32)))[(w > 0.2) & (g > 0.5)] for _, w, D, g in obs if g > 0.5]); rgb = rgb * float(torch.quantile(proj, fa('top', 0.97)))
else: rgb = rgb0.copy()
tr = T(rgb.astype(np.float32)); num = torch.zeros(len(Pt), device=DEV); den = torch.zeros(len(Pt), device=DEV); wsum = torch.zeros(len(Pt), device=DEV)
for v, w, D, g in obs: num += w * g * (D @ tr) / float(tr @ tr); den += w * g * g; wsum += w
m_new = (num / den.clamp(min=1e-6)).clamp(0, 1); dmp = fa('damp', 1.0); m_new = mkc + dmp * (m_new - mkc) if fa('rgb', 1) <= 0 else m_new; seen = (den / 0.3).clamp(0, 1)
cv_ = covt.cpu().numpy(); Dm = sum(w[:, None] * D / g for _, w, D, g in obs if g > 0.5) / wsum.clamp(min=1e-6)[:, None]; a_t = (m_new[:, None] * tr[None] - Dm).clamp(-fa('amax', 0.35), fa('amax', 0.35)) * (wsum / 0.3).clamp(0, 1)[:, None]   # what the one-chroma mask cannot give (lighter / other hue): albedo
zc = float(np.median(Vn[(wz > 0.8) & (Vn[:, 1] < 1.33)][:, 2])); az = torch.rad2deg(torch.atan2(Pt[:, 0].abs(), Pt[:, 2] - zc)); fr_t = 1 - ((az - fa('az0', 25)) / (fa('az1', 60) - fa('az0', 25))).clamp(0, 1); a_t = a_t * (fr_t * fr_t * (3 - 2 * fr_t))[:, None] * Wt.clamp(0, 1)[:, None]   # the neck sides belong to the profile drawings
tmp = np.zeros((H, W), np.float32); tmp[cv_] = m_new.cpu().numpy(); G = np.flipud(tmp).copy(); tmp = np.zeros((H, W), np.float32); tmp[cv_] = seen.cpu().numpy(); M = np.flipud(tmp).copy(); tmp = np.zeros((H, W), np.float32); tmp[cv_] = Wt.clamp(0, 1).cpu().numpy(); WM = np.flipud(tmp).copy()
ub = fa('uvblur', 5.0); cvf = cn.astype(np.float32); bl = lambda sg: cv2.GaussianBlur(G * M, (0, 0), sg) / np.maximum(cv2.GaussianBlur(M, (0, 0), sg), 1e-3)
c_ = np.clip(cv2.GaussianBlur(M, (0, 0), ub) / np.maximum(cv2.GaussianBlur(cvf, (0, 0), ub), 1e-3), 0, 1); Gl = c_ * bl(ub) + (1 - c_) * bl(fa('wide', 40.0))   # unseen texels: wide average of the seen mask
# outside the covered texels (island border pad, mip / bilinear bleed): nearest covered value
pad = cv2.GaussianBlur(Gl * cvf, (0, 0), 3) / np.maximum(cv2.GaussianBlur(cvf, (0, 0), 3), 1e-3); near = cv2.GaussianBlur(cvf, (0, 0), 3) > 0.02; Gl = np.where(cn, Gl, pad)
zone = np.where(cn, WM, cv2.GaussianBlur(WM * cvf, (0, 0), 3) / np.maximum(cv2.GaussianBlur(cvf, (0, 0), 3), 1e-3) * near); zone = np.clip((zone - fa('zlo', 0.0)) / max(1 - fa('zlo', 0.0), 1e-3), 0, 1)
AL = np.zeros((H, W, 3), np.float32)
if fa('albsolve', 1) > 0:
    tmp3 = np.zeros((H, W, 3), np.float32); tmp3[cv_] = a_t.cpu().numpy()[:, ::-1]; AL = np.flipud(tmp3).copy(); sa = fa('albblur', 6.0); AL = cv2.GaussianBlur(AL * cvf[..., None], (0, 0), sa) / np.maximum(cv2.GaussianBlur(cvf, (0, 0), sa), 1e-3)[..., None] * near[..., None]   # BGR like the texture
    if os.path.exists(GP) and 'fresh' not in sys.argv and 'alb' in np.load(GP).files: AL = AL + np.load(GP)['alb'].astype(np.float32)
np.savez(GP, alb=AL.astype(np.float16), mask=(255 * np.clip(Gl, 0, 1)).round().astype(np.uint8), zone=(255 * zone).round().astype(np.uint8), rgb=rgb, yaw=np.array([NY0, NY1]))
print('NECKPAINT23 solve', TAG, 'rgb', rgb.round(3).tolist(), '(was', rgb0.round(3).tolist(), ') yaw', (NY0, NY1), 'mask p5/50/95', np.percentile(Gl[zone > 0.5], [5, 50, 95]).round(2), 'seen share %.2f' % float((M[cn] > 0.5).mean()), 'alb |a| p50/p95', np.percentile(np.abs(AL[zone > 0.5]), [50, 95]).round(3), '->', GP, flush=True)
os.makedirs(f'{W15}/tmp/r23_skin', exist_ok=True); ys, xs = np.nonzero(zone > 0.01); cv2.imwrite(f'{W15}/tmp/r23_skin/neckmask_{TAG}.png', np.hstack([(255 * np.clip(Gl, 0, 1)).astype(np.uint8), 255 - mk0, (255 * zone).astype(np.uint8)])[ys.min():ys.max() + 1])
