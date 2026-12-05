# tonefix.py TAG [again] [k=v ..] : r19 skin tone. LOW-frequency, multi-view-consistent correction of the skin albedo (build/TAG_tex_final.png, in place; run after
# viewpaint.py / sidecard.py and before apply_fit.py) + skin look keys (grain / sheen uniforms of godot/shaders/paint_skin.gdshader) into build/TAG_look.json.
# Method: render every reference view with the fit's own shading model (fitlib Scene.render = paint_skin.gdshader), low-pass (masked Gaussian, sig px) the linear-RGB
# ratio drawing / render on PLAIN skin only (features, hair, strands, de-freckled drawing), sample it at the mesh VERTICES each view sees (weight = view priority x
# smoothstep(n.v) x mask confidence; front dominant), average the log-ratios, shrink weakly seen vertices to 0, smooth over the mesh and rasterise the per-vertex
# gain into UV space. A per-vertex field cannot make UV seams or stripes (the spherical UV is stretched under the jaw) and cannot carry freckles or hair strands.
# Ears (ear agent) and everything the drawings show as hair are left untouched. Repeated `iters` times (the correction is not exactly linear through the SH shade).
#   dedither=1 dsig=1.0 : ~1-texel smoothing of plain-skin texels (fit noise finer than a reference pixel); features untouched
#   again      : restart from build/TAG_tex_final_pretone.png (re-running on a tag that was already tone-fixed)
#   iters=3 sig=7 gain=1.0 clampv=0.30 (max |log gain|) wq=0.7 wp=1.0 (3/4 and profile view priority; front = 1; profiles at full weight keep the side texels they painted) shrink=0.15 smooth=3 (mesh Laplacian passes) edgepx=7 (px kept clear of the drawn / rendered silhouettes)
#   neckw=0 share of the correction applied below the jaw line (0: the neck disc got worse with it in every variant, the drawings disagree there); edge=auto|0|amount (side-of-face shade, shader term) az0 az1 nz0 nz1 ev = its gates
#   grain=.. gscale=.. spec=.. etc: see LOOK below. look=0 writes no look keys (texture only).
# Preview renders (fit shading, no hair) of the corrected texture: log/tonefix_TAG/VIEW.png  ->  tools/tonecheck.py TAG dir=log/tonefix_TAG
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
from fitlib import *
import nvdiffrast.torch as dr, geoclean
from tonecheck import plain, mblur
TAG = sys.argv[1]; A = dict(a.split('=') for a in sys.argv[2:] if '=' in a); fa = lambda k, d: float(A.get(k, d))
ITERS = int(fa('iters', 3)); SIG = fa('sig', 7); GAIN = fa('gain', 1.0); CLAMP = fa('clampv', 0.30); SHRINK = fa('shrink', 0.15); SMOOTH = int(fa('smooth', 3)); EDGEPX = int(fa('edgepx', 7))
VIEWS_ = [('head_front', 1.0), ('head_q34_l', fa('wq', 0.7)), ('head_q34_r', fa('wq', 0.7)), ('head_profile_l', fa('wp', 1.0)), ('head_profile_r', fa('wp', 1.0))]
# look keys for paint_skin.gdshader (all default 0 = off in the shader). Values measured with tools/tonecheck.py against the drawing's grain, see the r19 skin checkpoint lines.
LOOK = dict(grain_amount=fa('grain', 0.0085), grain_freq=fa('gscale', 1400.0), grain_chroma=fa('gchroma', 0.6), grain_low=fa('glow', 0.9), grain_aa=fa('gaa', 2.5),
            sheen_amount=0.0, sheen_power=fa('specpow', 24.0), sheen_x=fa('specx', 0.0), sheen_y=fa('specy', 0.0), sheen_vmin=fa('specv0', 0.47), sheen_vmax=fa('specv1', 0.70))   # v gate = lower lip .. top of the nose bridge
# edge = side-of-face shade of the front / 3/4 drawings (see paint_skin.gdshader): gates fixed here, amounts per channel solved below (edge=auto) or given (edge=0 off, edge=0.3)
EDGE = dict(edge_az0=fa('az0', 0.10), edge_az1=fa('az1', 0.145), edge_nz0=fa('nz0', 0.50), edge_nz1=fa('nz1', 0.78), edge_vmin=fa('ev', 0.38), edge_out=fa('eout', 0.30), edge_dn0=fa('dn0', 0.60), edge_dn1=fa('dn1', 0.90)); EDGE_AMT = np.zeros(3, np.float32)   # RGB log darkening
def edge_gate(uv, nz, nx, ny):
    return (1 - sstep(EDGE['edge_dn0'], EDGE['edge_dn1'], -ny)) * sstep(EDGE['edge_az0'], EDGE['edge_az1'], np.abs(uv[..., 0] - 0.5)) * (1 - sstep(EDGE['edge_nz0'], EDGE['edge_nz1'], nz)) * sstep(EDGE['edge_vmin'], EDGE['edge_vmin'] + 0.04, uv[..., 1]) * sstep(0.0, EDGE['edge_out'], nx * np.sign(uv[..., 0] - 0.5))
st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); S = Scene(f'{W15}/build/r13d_base.npz'); b = S.D['Body']
Vb = T(st['Vb']); tri = S.btri.long(); nT = len(tri); skin_t = S.tri_inner < 0.5; nrm = vnormals(Vb, S.ntri); sh = T(st['sh']); nV = len(Vb)
pt = f'{W15}/build/{TAG}_tex_final.png'; p0 = f'{W15}/build/{TAG}_tex_final_pretone.png'
if 'again' in sys.argv and os.path.exists(p0): tex0 = cv2.imread(p0)
else: tex0 = cv2.imread(pt); cv2.imwrite(p0, tex0)
H, W = tex0.shape[:2]; tex0 = tex0.astype(np.float32) / 255.0
etex = T(cv2.imread(f'{W15}/build/{TAG}_etex_final.png')[::-1, :, ::-1].copy() / 255.0)
def sstep(a, b_, x): tt = np.clip((x - a) / (b_ - a), 0, 1); return tt * tt * (3 - 2 * tt)
lin = lambda x: np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4); srgb = lambda x: np.where(x <= 0.0031308, x * 12.92, 1.055 * np.clip(x, 1e-6, None) ** (1 / 2.4) - 0.055)
_V0, _tri, _A, _N, _sk = geoclean.topo(); deg = np.maximum(np.asarray(_A.sum(1)).ravel(), 1)
Vn = Vb.cpu().numpy()
# vertices that never get a correction: ears (+2 rings, soft), below the collar line
ear = geoclean.grow(b['w_ears'] > 0.5, _A, 2).astype(np.float32); keepw = 1 - ear
for _ in range(3): keepw = np.minimum(keepw, (_A @ keepw) / deg * 0.5 + keepw * 0.5)
keepw = keepw * sstep(1.27, 1.30, Vn[:, 1])
# lips and the nose base keep their fitted colour: vertices inside the drawn lips / nostril zone of the front view (+ margin) get no correction, soft falloff over 2 rings
def _lipv():
    t = target('head_front'); p = T(st['cam_head_front']); B = cam_basis(p[0], p[1], p[2]); cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=T(st['camt_head_front']) + p[4] * B[0] + p[5] * B[1])
    _, pix, _ = project(Vb, cam, 1024); pix = pix.cpu().numpy().round().astype(int).clip(0, 1023); lm_ = cv2.dilate(t['masks']['lips'].astype(np.uint8), np.ones((int(fa('lippx', 31)),) * 2, np.uint8))
    if t['lm'] is not None: cv2.ellipse(lm_, (int(t['lm'][2, 0]), int(t['lm'][2, 1]) + 2), (40, 22), 0, 0, 360, 1, -1)   # nose base / nostrils: geometry + paint there belong to the face lead (dark folds would pull the gain up)
    return (lm_[pix[:, 1], pix[:, 0]] > 0) & ((nrm @ B.T)[:, 2].cpu().numpy() > 0.1) & (Vn[:, 2] > 0.05)
lipw = 1 - _lipv().astype(np.float32)
for _ in range(2): lipw = np.minimum(lipw, (_A @ lipw) / deg * 0.5 + lipw * 0.5)
keepw = keepw * lipw
nn_ = nrm.cpu().numpy(); keepw = keepw * (1 - sstep(-0.25, -0.60, nn_[:, 1]))   # down-facing skin (jaw underside): no primary drawing shows it; its samples are jaw-line misfit
NECKW = fa('neckw', 0.0); keepw = keepw * (NECKW + (1 - NECKW) * sstep(1.350, 1.378, Vn[:, 1]))   # neck (below the jaw line): the drawings disagree there (front vs 3/4), so only part of the correction
# UV raster of all skin triangles (once): per-texel barycentric lookup of a per-vertex field
# Hidden geometry shares texels with the visible skin in the spherical UV (the MakeHuman tongue lies on the chin-to-neck centre line: it left an uncorrected light
# stripe down the chin). Depth = distance from the UV centre, so the OUTERMOST surface owns each texel.
sel = torch.nonzero(skin_t)[:, 0]; cuv = S.buv.reshape(nT, 3, 2)[sel].reshape(-1, 2)
rad = (Vb - T([0.0, YC, AXZ])).norm(dim=1)[tri[sel]].reshape(-1, 1); cl = torch.cat([cuv * 2 - 1, (0.9 - rad * 4.0).clamp(-0.95, 0.95), torch.ones_like(cuv[:, :1])], 1)
ti = torch.arange(len(sel) * 3, device=DEV).reshape(-1, 3).int(); r_uv, _ = dr.rasterize(ctx(), cl[None], ti, (H, W)); cov_uv = (r_uv[0, ..., 3] > 0)
def field_to_tex(f):
    """per-vertex (nV,3) -> texture-space image (H,W,3), image row order (v up -> flipped), 0 outside skin triangles (then padded outwards a few texels)"""
    att = T(f)[tri[sel]].reshape(-1, 3).contiguous(); a_, _ = dr.interpolate(att[None], r_uv, ti); a_ = a_[0] * cov_uv[..., None]
    im = np.flipud(a_.cpu().numpy()).copy(); cm = np.flipud(cov_uv.cpu().numpy()).astype(np.float32)
    # pad: normalised blur fills a 6-texel border outside the triangles so bilinear / mip sampling at chart borders never reads an uncorrected texel
    d = cv2.GaussianBlur(cm, (0, 0), 3); n = cv2.GaussianBlur(im, (0, 0), 3); pad = (cm < 0.5) & (d > 0.02); im[pad] = n[pad] / d[pad][:, None]
    return im
def cam_of(v):
    p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]
    return dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt), B, tgt
REF = {}
def ref_of(v):
    if v not in REF:
        t = target(v); clean = t['img'].cpu().numpy()[..., ::-1].copy()   # BGR float, de-freckled
        REF[v] = (clean, plain((clean * 255).astype(np.uint8)))
    return REF[v]
def render(v, texnp):
    """fit-shading render of view v with texture texnp (BGR float image order). returns BGR float image on the metric's grey background, skin coverage mask, per-vertex (pix, nz, visible)"""
    cam, B, tgt = cam_of(v); Ve = S.eyes(T(st['ec']), T(st['es']), T(st['gaze_' + v])); tex = T(texnp[::-1, :, ::-1].copy())
    with torch.no_grad():
        col, m_all, m_eye, aux = S.render(Vb, Ve, cam, tex, etex, sh, 1024)
        _, pix, qz = project(Vb, cam, 1024); nz = (nrm @ B.T)[:, 2]
        # z-buffer from the same raster: depth of the visible surface per pixel
        V = torch.cat([Vb, Ve]); fnz = (torch.cross(V[S.ptri[:, 1]] - V[S.ptri[:, 0]], V[S.ptri[:, 2]] - V[S.ptri[:, 0]], dim=1) @ B.T)[:, 2]; keep = torch.nonzero((fnz > 0) | (S.is_eye_tri > 0.5))[:, 0]
        clip, _, _ = project(V, cam, 1024); c = clip.clone(); c[:, 1] = -c[:, 1]; rast, _ = dr.rasterize(ctx(), c[None], S.ptri[keep], (1024, 1024))
        zq = ((V - tgt) @ B.T)[:, 2:3].contiguous(); zb, _ = dr.interpolate(zq[None], rast, S.ptri[keep]); zb = torch.where(rast[0, ..., 3] > 0, zb[0, ..., 0], torch.full_like(zb[0, ..., 0], -9.0))
        ix = pix[:, 0].round().long().clamp(0, 1023); iy = pix[:, 1].round().long().clamp(0, 1023)
        vis = (qz >= zb[iy, ix] - 0.0015) & (pix[:, 0] > 2) & (pix[:, 0] < 1021) & (pix[:, 1] > 2) & (pix[:, 1] < 1021)
        nvw = (nrm @ B.T)
        nxi, _ = dr.interpolate(torch.cat([nvw, torch.zeros_like(Ve)])[None].contiguous(), rast, S.ptri[keep]); nxi = F.normalize(nxi[0], dim=-1); render.nx = nxi[..., 0].cpu().numpy(); render.ny = nxi[..., 1].cpu().numpy()
    render.nimg = aux['nz'].cpu().numpy(); render.uv = aux['uv'][0].cpu().numpy()
    im = col.cpu().numpy()[..., ::-1]; cov = m_all.cpu().numpy(); skin = (cov > 0.99) & (m_eye.cpu().numpy() < 0.01)
    render.e = edge_gate(render.uv, render.nimg, render.nx, render.ny) * skin
    if EDGE_AMT.any(): im = np.where(skin[..., None], srgb(lin(im) * np.exp(-render.e[..., None] * EDGE_AMT[::-1])), im)   # the shader's edge term (BGR here)
    im = im + (1 - cov[..., None]) * (209 / 255.0)
    render.nimg = aux['nz'].cpu().numpy(); render.uv = aux['uv'][0].cpu().numpy()   # per-pixel view-space normal z (for the residual-vs-facing analysis)
    return im.astype(np.float32), skin, pix.cpu().numpy(), nz.cpu().numpy(), vis.cpu().numpy(), nvw.cpu().numpy()
def samp(img, pix):
    n_ = len(pix); k_ = (-n_) % 2048; ax = np.pad(pix[:, 0].astype(np.float32), (0, k_)).reshape(-1, 2048); ay = np.pad(pix[:, 1].astype(np.float32), (0, k_)).reshape(-1, 2048)
    o_ = cv2.remap(img, ax, ay, cv2.INTER_LINEAR); return o_.reshape(-1, *o_.shape[2:])[:n_]
out = f'{W15}/log/tonefix_{TAG}'; os.makedirs(out, exist_ok=True)
# who decides which skin: the front + 3/4 drawings own the front of the face, the profile drawings own the side of the head (the texels viewpaint painted from them);
# the shader's edge term is what reconciles the two on the side texels, so the albedo is never asked to average drawings that disagree
vuv = np.zeros((nV, 2), np.float32); vuv[b['tri'].reshape(-1)] = S.buv.cpu().numpy(); sidev = sstep(EDGE['edge_az0'], EDGE['edge_az1'], np.abs(vuv[:, 0] - 0.5)) if A.get('split', '1') == '1' else np.full(nV, 0.5, np.float32)
F_tot = np.zeros((nV, 3), np.float32); tex = tex0; SH_DATA = []
def valid_of(im, skin, pl):
    dark = cv2.dilate((im.max(-1) < 0.42).astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)   # render features (nostrils, lash paint, lip line)
    return cv2.erode(pl.astype(np.uint8), np.ones((EDGEPX, EDGEPX), np.uint8)).astype(bool) & cv2.erode(skin.astype(np.uint8), np.ones((EDGEPX + 6, EDGEPX + 6), np.uint8)).astype(bool) & ~dark   # stay off both silhouettes: outline misfit is geometry, not tone
if A.get('edge', 'auto') == 'auto':
    # least squares for the per-channel edge amount: log(drawing / render) = -amt * gate, over plain-skin pixels of the three primary views (side texels in and around the gate);
    # the profiles are not in the solve: the gate is ~0 wherever they look (outward-turn + n.z gates), which is the point of the term
    num = np.zeros(3); den = 0.0
    for v, wv in VIEWS_[:3]:
        im, skin, *_ = render(v, tex); ref, pl = ref_of(v); valid = valid_of(im, skin, pl); e = render.e
        lr = np.log(np.maximum(mblur(lin(ref), valid, 3.0), 1e-3) / np.maximum(mblur(lin(im), valid, 3.0), 1e-3)); k = valid & ((e > 0.02) | (np.abs(render.uv[..., 0] - 0.5) > EDGE['edge_az0']))
        num += wv * (lr[k] * e[k][:, None]).sum(0); den += wv * (e[k] ** 2).sum()
    EDGE_AMT[:] = np.clip(-(num / max(den, 1e-6))[::-1], 0, 0.6)
elif float(A['edge']) > 0: EDGE_AMT[:] = float(A['edge']) * np.array([fa('er', 1), fa('eg', 1), fa('eb', 1)])
print('TONEFIX', TAG, 'edge amount RGB (log)', np.round(EDGE_AMT, 3), EDGE, flush=True)
for it in range(ITERS + 1):
    acc = np.zeros((nV, 3), np.float32); ws = np.zeros(nV, np.float32); rep = []
    for wv_i, (v, wv) in enumerate(VIEWS_):
        im, skin, pix, nz, vis, nvw = render(v, tex); ref, pl = ref_of(v)
        if it == 0: cv2.imwrite(f'{out}/pre_{v}.png', (im * 255).clip(0, 255).astype(np.uint8))
        if it == ITERS:
            cv2.imwrite(f'{out}/{v}.png', (im * 255).clip(0, 255).astype(np.uint8))
            if wv_i < 3:   # keep what the sheen solve needs (primary views)
                lum = lambda x: lin(x) @ np.array([0.0722, 0.7152, 0.2126], np.float32)
                g = (render.uv[..., 1] > LOOK['sheen_vmin']) & (render.uv[..., 1] < LOOK['sheen_vmax']) & valid_of(im, skin, pl)
                SH_DATA.append((lum(ref) - lum(im), g, np.stack([render.nx, render.ny, render.nimg], -1)))
            continue
        valid = valid_of(im, skin, pl)
        lr = np.log(np.maximum(mblur(lin(ref), valid, SIG), 1e-3) / np.maximum(mblur(lin(im), valid, SIG), 1e-3)).astype(np.float32)   # BGR log gain
        conf = cv2.GaussianBlur(valid.astype(np.float32), (0, 0), SIG)
        if it == 0 or it == ITERS - 1: np.savez_compressed(f'{out}/resid{it}_{v}.npz', lr=lr.astype(np.float16), valid=valid, nz=render.nimg.astype(np.float16), uv=render.uv.astype(np.float32))
        w = wv * sstep(0.15, 0.60, nz) * vis * sstep(0.35, 0.85, samp(conf, pix)) * keepw * (sidev if 'profile' in v else 1 - sidev)
        acc += w[:, None] * samp(lr, pix); ws += w; rep.append(f'{v[5:]} {np.abs(lr[valid]).mean():.3f}')
    if it == ITERS: break
    f = acc / (ws + SHRINK)[:, None]
    for _ in range(SMOOTH): f = 0.5 * f + 0.5 * (_A @ f) / deg[:, None]
    F_tot = np.clip(F_tot + GAIN * f, -CLAMP, CLAMP) * keepw[:, None]
    rough = float(np.sqrt((((_A @ F_tot) / deg[:, None] - F_tot)[ws > 0.3] ** 2).mean()))
    tex = srgb(np.clip(lin(tex0) * np.exp(field_to_tex(F_tot)), 0, 1)).astype(np.float32)
    print('TONEFIX', TAG, 'iter', it, 'mean |log gain residual| per view:', ' '.join(rep), '| field mean', np.round(F_tot[ws > 0.3].mean(0), 3), 'p99 |f|', round(float(np.percentile(np.abs(F_tot), 99)), 3), 'roughness (rms vertex - ring mean)', round(rough, 4), flush=True)
# de-dither: the fitted texture carries texel-to-texel noise (checkerboard streaks, Adam noise on texels finer than a reference pixel: 1 texel = 0.7 px at the
# reference scale, so nothing constrained it). On plain skin (no edge nearby) texels take a ~1-texel Gaussian; features keep every texel. The grain the drawing
# really has is added by the shader at a controlled amplitude instead.
if A.get('dedither', '1') == '1':
    DS = fa('dsig', 1.0); b2 = cv2.GaussianBlur(tex, (0, 0), 2.0); b6 = cv2.GaussianBlur(tex, (0, 0), 6.0); edge_ = cv2.GaussianBlur(np.abs(b2 - b6).max(-1), (0, 0), 3.0)
    wd = (1 - sstep(0.012, 0.030, edge_))[..., None]; tex = (tex * (1 - wd) + cv2.GaussianBlur(tex, (0, 0), DS) * wd).astype(np.float32)
    print('TONEFIX', TAG, 'de-dither: share of texels smoothed', round(float(wd.mean()), 3), flush=True)
cv2.imwrite(pt, (tex * 255 + 0.5).clip(0, 255).astype(np.uint8))
np.save(f'{out}/field.npy', F_tot)
gim = np.exp(field_to_tex(F_tot)); cv2.imwrite(f'{out}/gain.jpg', cv2.resize(((gim - 1) * 2 + 0.5).clip(0, 1) * 255, (1024, 1024), interpolation=cv2.INTER_AREA).astype(np.uint8))
# sheen: one view-space lobe  amount * pow(max(n.d, 0), power)  solved from what is still missing after the tone fix (drawing - render, linear luminance, local
# mean removed so only compact highlights count) inside the v gate, over the three primary views: grid over direction and power, least-squares amount.
SPEC = A.get('spec', 'auto')
if SPEC == 'auto' and SH_DATA:
    best = (0.0, 0, 0, 24.0, 0.0); hp = lambda x, m: (x - mblur(x, m, 14.0))
    Rs = [hp(cv2.GaussianBlur(r, (0, 0), 1.2), g)[g] for r, g, n in SH_DATA]; Rall = np.concatenate(Rs); tot = float((Rall ** 2).sum())
    for pw in (16.0, 32.0, 64.0, 128.0):
        for sx in np.arange(-0.3, 0.31, 0.1):
            for sy in np.arange(-0.1, 0.51, 0.1):
                d = np.array([sx, sy, np.sqrt(1 - sx * sx - sy * sy)], np.float32)
                Bs = np.concatenate([hp(np.clip(n @ d, 0, 1) ** pw * g, g)[g] for r, g, n in SH_DATA]); bb = float((Bs ** 2).sum())
                if bb < 1e-9: continue
                amt = float((Rall * Bs).sum() / bb); ev = amt * amt * bb / tot if amt > 0 else 0.0
                if ev > best[0]: best = (ev, float(sx), float(sy), pw, amt)
    print('TONEFIX', TAG, 'sheen solve: explained variance %.3f dir x %.1f y %.1f power %.0f amount %.4f' % best, flush=True)
    if best[0] > 0.02: LOOK.update(sheen_amount=best[4] * fa('specgain', 1.0), sheen_x=best[1], sheen_y=best[2], sheen_power=best[3])
elif SPEC != 'auto': LOOK['sheen_amount'] = float(SPEC)
if A.get('look', '1') != '0':
    if EDGE_AMT.any(): m_ = float(EDGE_AMT.max()); LOOK.update(EDGE, edge_amount=m_, edge_r=float(EDGE_AMT[0] / m_), edge_g=float(EDGE_AMT[1] / m_), edge_b=float(EDGE_AMT[2] / m_))
    pl_ = f'{W15}/build/{TAG}_look.json'; look = json.load(open(pl_)); look['paint'].update({k: (round(v, 5) if isinstance(v, float) else v) for k, v in LOOK.items()}); json.dump(look, open(pl_, 'w'), indent=1)
print('TONEFIX', TAG, 'done; verts corrected', int((np.abs(F_tot).max(1) > 0.01).sum()), 'look', {k: v for k, v in LOOK.items() if v})
