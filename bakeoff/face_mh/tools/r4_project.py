"""r4_project.py CFG.json: project front/side face paintings (in r4_lib.Cam frames) onto the Head's face_uv.
cfg: {"uvmaps": npz from r4_uvmaps.py, "dump": dump dir (Head/Eye occluders, basis), "views": [{"yaw":0,"img":..,"guide":..,
"eyewarp":true}], "mode": "paint" (paintings carry the skin) | "decal" (RGBA decal over a flat skin), "skin": [r,g,b],
"power": 4, "out": dir, "eye_from": view index for the eyeball texture (paint mode)}
Visibility: z-buffer of head + eyeballs per view; weight = (n.v)^power. Uncovered texels -> smooth skin fill.
Writes out/skin.png (2048), out/eye_tex.png (eyeball texture, front_char_cam frame), out/cover.png."""
import sys, os, json, numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(__file__)); from r4_lib import raster, Cam, load_dump
C = json.load(open(sys.argv[1])); OUT = C['out']; os.makedirs(OUT, exist_ok=True)
U = np.load(C['uvmaps']); pos, nrm, valid = U['pos'], U['nrm'], U['valid']; RES = pos.shape[0]
h = load_dump(os.path.join(C['dump'], 'dump_Head.npz')); HV = h.get('sk_Basis', h['V']) + (np.load(C['delta']) if C.get('delta') else 0); HT = h['Tv']
occ = [(HV, HT)]
for n in ('Eye.L', 'Eye.R'):
    p = os.path.join(C['dump'], f'dump_{n}.npz')
    if os.path.exists(p): e = load_dump(p); occ.append((e.get('sk_Basis', e['V']), e['Tv']))
def load_img(p, S):
    im = Image.open(p).convert('RGBA');
    if im.size != (S, S): im = im.resize((S, S), Image.LANCZOS)
    return np.asarray(im).astype(float) / 255
def eye_warp(img, gw, S):
    """per eye: scale the painted eye (non-skin blob near the geometric opening) onto the geometric opening (gw = visible
    eyeball pixels from the geometry raster)"""
    gw = ndi.binary_opening(gw, iterations=1)
    lab, nl = ndi.label(gw); sz = ndi.sum(gw, lab, range(1, nl + 1))
    comps = [l + 1 for l in np.argsort(sz)[::-1] if sz[l] > 150][:2]
    yy, xx = np.mgrid[0:S, 0:S].astype(float); srcx, srcy = xx.copy(), yy.copy(); rep = []
    rgb = img[..., :3]
    for l in comps:
        m = lab == l; ys, xs = np.nonzero(m); gx0, gx1, gy0, gy1 = xs.min(), xs.max(), ys.min(), ys.max()
        w_, h_ = gx1 - gx0, gy1 - gy0
        win = (xx > gx0 - 0.35 * w_) & (xx < gx1 + 0.35 * w_) & (yy > gy0 - 0.25 * h_) & (yy < gy1 + 0.45 * h_)
        sk = np.median(rgb[win & ~m], 0) if (win & ~m).any() else rgb[win].mean(0)
        lum = rgb.mean(2); sat = rgb.max(2) - rgb.min(2)
        eye = win & ((lum < 0.45) | ((lum > 0.86) & (sat < 0.08)))
        eye = ndi.binary_opening(eye, iterations=2)
        lb, nb = ndi.label(eye)
        if nb == 0: continue
        cnt = ndi.sum(eye, lb, range(1, nb + 1)); keep = np.isin(lb, 1 + np.nonzero(cnt > 0.08 * cnt.max())[0]) & eye
        # drop strokes above the opening top - 0.2h (brows)
        keep &= yy > gy0 - 0.2 * h_
        ys2, xs2 = np.nonzero(keep); px0, px1, py0, py1 = np.percentile(xs2, 1), np.percentile(xs2, 99), np.percentile(ys2, 1), np.percentile(ys2, 99)
        sx, sy = (px1 - px0) / max(w_, 1), (py1 - py0) / max(h_, 1)
        gcx, gcy, pcx, pcy = (gx0 + gx1) / 2, (gy0 + gy1) / 2, (px0 + px1) / 2, (py0 + py1) / 2
        d = np.maximum(np.abs(xx - gcx) / (0.5 * w_), np.abs(yy - gcy) / (0.5 * h_))
        wt = np.clip((2.0 - d) / 0.8, 0, 1)
        srcx = srcx * (1 - wt) + (pcx + (xx - gcx) * sx) * wt; srcy = srcy * (1 - wt) + (pcy + (yy - gcy) * sy) * wt
        rep.append(dict(geo=[int(gx0), int(gy0), int(gx1), int(gy1)], paint=[float(px0), float(py0), float(px1), float(py1)]))
    out = np.stack([ndi.map_coordinates(img[..., k], [srcy, srcx], order=1, mode='nearest') for k in range(img.shape[2])], -1)
    return out, rep, gw, comps, lab
acc = np.zeros((RES, RES, 4)); wsum = np.zeros((RES, RES)); w0sum = np.zeros((RES, RES)); rep = {}
eye_src = None
for vi, v in enumerate(C['views']):
    cam = Cam(v['yaw'], S=v.get('S', 1024)); S = cam.S
    img = load_img(v['img'], S)
    if C.get('flatten'):
        # delight: flatten the painting's low-frequency luminance on skin to the front painting's skin level (keeps blush
        # chroma, line art and small shading; removes baked form shading and per-view exposure differences)
        rgb = img[..., :3]; lum = rgb @ [0.3, 0.59, 0.11]; sat = rgb.max(2) - rgb.min(2)
        fg = ~((rgb.min(2) > 0.97))
        skinm = fg & (lum > 0.45) & (sat < 0.35) & (sat > 0.04)
        sg = C['flatten']; num = ndi.gaussian_filter(lum * skinm, sg); den = ndi.gaussian_filter(skinm.astype(float), sg)
        low = np.where(den > 0.05, num / np.maximum(den, 1e-6), np.median(lum[skinm]))
        if vi == 0: TARGET = float(np.median(lum[skinm]))
        f = np.clip(TARGET / np.maximum(low, 1e-3), 0.8, 1.35)
        img = img.copy(); img[..., :3] = np.clip(rgb * f[..., None], 0, 1)
    zb = tid = bary = None; ntri = []
    for k, (V, T) in enumerate(occ):
        zb, tid, bary = raster(*cam.proj(V), T, S, zb, tid, bary, sum(ntri)); ntri.append(len(T))
    eyevis = tid >= ntri[0]
    if v.get('eyewarp'):
        img, r, gw, comps, lab = eye_warp(img, eyevis, S); rep[v['yaw']] = r
    if v.get('mouthwarp'):
        # move the painted lip line onto the geometric lip seam (vertical shift, feathered window round the mouth)
        Jm = np.array(json.load(open(C['corr']))['J3']); sz_ = float(np.nanmean(Jm[[13, 14, 78, 308]][:, 2]))
        c0 = Jm[61].copy(); c1 = Jm[291].copy(); c0[2] = c1[2] = sz_
        (xa, xb), (ya, yb), _ = cam.proj(np.array([c0, c1]))
        x0_, x1_ = int(min(xa, xb)), int(max(xa, xb)); ys_ = (ya + yb) / 2; win = int(C.get('mouth_win', 0.004) / cam.half * S / 2)
        sub = img[int(ys_ - win):int(ys_ + win), x0_ + (x1_ - x0_) // 5:x1_ - (x1_ - x0_) // 5, :3] @ [0.3, 0.59, 0.11]
        dy = float(np.median(np.argmin(sub, axis=0))) + int(ys_ - win) - ys_
        yy, xx = np.mgrid[0:S, 0:S].astype(float)
        fx_ = np.clip(1 - (np.abs(xx - (x0_ + x1_) / 2) - (x1_ - x0_) / 2) / 25, 0, 1); fy_ = np.clip(1 - np.abs(yy - ys_) / (2.5 * win), 0, 1)
        wt = fx_ * fy_
        img = np.stack([ndi.map_coordinates(img[..., k], [yy + dy * wt, xx], order=1, mode='nearest') for k in range(img.shape[2])], -1)
        rep.setdefault('mouth', {})[v['yaw']] = round(dy, 1)
    if C.get('clean_lower'):
        # painted lower lashes / specks: dark pixels in a band below each geometric eye opening -> skin (image space)
        ev_ = ndi.binary_opening(eyevis, iterations=1); n_ = C['clean_lower']
        below = np.zeros_like(ev_)
        for k in range(1, n_ + 1): below[k:] |= ev_[:-k]
        side = ndi.binary_dilation(ev_, iterations=C.get('clean_side', 6)) & ~ev_
        band = (below | side) & ~ev_
        # keep the upper lash + flick: drop band pixels above the opening's vertical centre
        ys = np.nonzero(ev_)[0]; lab_, nl_ = ndi.label(ev_)
        for l in range(1, nl_ + 1):
            yy_, xx_ = np.nonzero(lab_ == l); cy_ = yy_.mean(); x0_, x1_ = xx_.min() - 12, xx_.max() + 12
            band[:int(cy_), x0_:x1_] = False
        lum_ = img[..., :3] @ [0.3, 0.59, 0.11]
        bad = band & (lum_ < C.get('clean_lum', 0.62))
        ok = ~bad & ~ev_ & (lum_ > 0.5); sg = 4
        num = np.stack([ndi.gaussian_filter(img[..., k] * ok, sg) for k in range(3)], -1); den = ndi.gaussian_filter(ok.astype(float), sg)[..., None]
        img = img.copy(); img[..., :3] = np.where(bad[..., None], (num / np.maximum(den, 1e-6))[..., :3], img[..., :3])
        Image.fromarray((img[..., :3] * 255).astype(np.uint8)).save(os.path.join(OUT, f'clean_{int(v["yaw"]):03d}.png'))
        Image.fromarray((img[..., :3] * 255).astype(np.uint8)).save(os.path.join(OUT, f'warped_{int(v["yaw"]):03d}.png'))
        if vi == C.get('eye_from', 0): eye_src = (cam, img, np.isin(lab, comps))
    elif vi == C.get('eye_from', 0): eye_src = (cam, img, eyevis)
    X, Y, Z = cam.proj(pos.reshape(-1, 3)); X, Y, Z = X.reshape(RES, RES), Y.reshape(RES, RES), Z.reshape(RES, RES)
    xi, yi = np.clip(X.astype(int), 0, S - 1), np.clip(Y.astype(int), 0, S - 1)
    zmin = zb[yi, xi]
    zmin2 = ndi.minimum_filter(zb, 3)[yi, xi]
    vis = valid & (Z <= np.maximum(zmin, zmin2) + v.get('zeps', 0.0015)) & (X >= 0) & (X < S) & (Y >= 0) & (Y < S)
    ndv = (nrm.reshape(-1, 3) @ cam.viewdir()).reshape(RES, RES)
    w = np.where(vis, np.clip(ndv, 0, 1) ** C.get('power', 4), 0) * v.get('gain', 1.0)
    if v.get('min_ndv'): w *= ndv > v['min_ndv']
    smp = np.stack([ndi.map_coordinates(img[..., k], [Y - 0.5, X - 0.5], order=1, mode='nearest') for k in range(4)], -1)
    w0sum += w
    if C.get('mode') == 'decal':
        acc[..., :3] += smp[..., :3] * (smp[..., 3] * w)[..., None]; acc[..., 3] += smp[..., 3] * w
    else:
        acc += smp * w[..., None]
    wsum += w
    Image.fromarray((np.clip(w, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, f'w_{int(v["yaw"]):03d}.png'))
skin = np.array(C.get('skin', [246, 222, 206])) / 255
if C.get('mode') == 'decal':
    a = np.clip(acc[..., 3] / np.maximum(w0sum, 1e-9), 0, 1) * np.clip(w0sum / C.get('wfull', 0.15), 0, 1)
    colp = acc[..., :3] / np.maximum(acc[..., 3:4], 1e-9)
    tex = skin[None, None] * (1 - a[..., None]) + colp * a[..., None]
else:
    col = acc[..., :3] / np.maximum(wsum[..., None], 1e-9)
    cov = np.clip(wsum / C.get('wfull', 0.12), 0, 1) * valid
    good = cov > 0.6
    sk = np.median(col[good & (np.linalg.norm(col - np.median(col[good], 0), axis=2) < 0.12)], 0)
    sig = 20; num = np.stack([ndi.gaussian_filter(col[..., k] * good, sig) for k in range(3)], -1); den = ndi.gaussian_filter(good.astype(float), sig)[..., None]
    fill = np.where(den > 0.02, num / np.maximum(den, 1e-6), sk); fill = fill * np.clip(den / 0.3, 0, 1) + sk * (1 - np.clip(den / 0.3, 0, 1))
    tex = col * cov[..., None] + fill * (1 - cov[..., None]); skin = sk
# white (sclera-like) paint landing on head skin (lid margins next to the warped eyes) -> filled from the surrounding skin
if C.get('mode') != 'decal' and C.get('no_white_skin', True):
    lum = tex @ [0.3, 0.59, 0.11]; sat = tex.max(2) - tex.min(2)
    wh = valid & (lum > C.get('white_lum', 0.86)) & (sat < C.get('white_sat', 0.10)) & (cov > 0.3)
    wh = ndi.binary_dilation(wh, iterations=2) & valid
    ok = valid & ~wh; sig = 6
    num = np.stack([ndi.gaussian_filter(tex[..., k] * ok, sig) for k in range(3)], -1); den = ndi.gaussian_filter(ok.astype(float), sig)[..., None]
    tex = np.where(wh[..., None], num / np.maximum(den, 1e-6), tex); print('white-on-skin texels filled', int(wh.sum()))
# pad outside the islands (bleed) so mip/bilinear never pulls black
inv = ~valid; _, (iy, ix) = ndi.distance_transform_edt(inv, return_indices=True); tex = tex[iy, ix]
Image.fromarray((np.clip(tex, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, 'skin.png'))
Image.fromarray((np.clip(wsum / max(wsum.max(), 1e-9), 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, 'cover.png'))
# eyeball texture (paint mode): front painting inside the geometric eye openings, sclera outside
if C.get('mode') != 'decal' and eye_src is not None:
    cam, img, emask = eye_src; S = cam.S
    fc = json.load(open(C['front_char_cam'])); R = 1024
    vv, uu = np.mgrid[0:R, 0:R] + 0.5
    wx = (uu / R - 0.5) * fc['ortho'] + fc['cx']; wz = (0.5 - vv / R) * fc['ortho'] + fc['cz']
    X = (wx - cam.cx) / cam.half * S / 2 + S / 2; Y = -(wz - cam.cz) / cam.half * S / 2 + S / 2
    smp = np.stack([ndi.map_coordinates(img[..., k], [Y - 0.5, X - 0.5], order=1, mode='nearest') for k in range(3)], -1)
    m = ndi.map_coordinates(ndi.binary_dilation(emask, iterations=2).astype(float), [Y - 0.5, X - 0.5], order=1) if emask is not None else np.ones((R, R))
    scl = np.array(C.get('sclera', [248, 248, 250])) / 255
    et = smp * m[..., None] + scl * (1 - m[..., None])
    Image.fromarray((np.clip(et, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, 'eye_tex.png'))
json.dump({'eyewarp': rep, 'skin': (np.array(skin) * 255).round().tolist()}, open(os.path.join(OUT, 'project_report.json'), 'w'), indent=1, default=float)
print('PROJECT', OUT, rep)
