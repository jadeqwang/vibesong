# nside27.py TAG [k=v ..] : r24 neck fork. Texture step, run after nfill25 and BEFORE iriswarp23 / neckalpha21 (alpha kept): edits build/TAG_tex_final.png in place
# (backup build/TAG_tex_final_prenside27.png; a present backup is taken as the start, so the step can be repeated).
# Side skin (neck side under / behind the ear, cheek side, temple above the ear) = real re-projection of the PROFILE drawings' mid-frequency content onto the texels:
#   band-pass gain  g = [blur_s(D) / blur_s(R)] / [blur_L(D) / blur_L(R)]   (D = profile drawing, R = Godot render of TAGR at the same solved camera; linear rgb; blurs are
#   normalised over 'skin in both' pixels, so hair pixels never enter: skin carries no hair). Scales s..L (default 4..40 px at 1024) are the pale bands / blotches / patch
#   borders; everything smoother than L (the drawn side shading, the under-jaw shadow) is left to the albedo as it is + the profile tone term (pjtone26), so the two do not fight.
#   Texels take g where a profile camera sees them (z-buffer test against the body, facing > nv0..nv1), low-passed 2 texels, inside the zone (not facing the front camera).
#   solve=TAGR out=FILE [pass2=FILE0 : FILE0 is multiplied in, for a refine pass solved on a render that already carries FILE0] ; gain=FILE : apply a frozen gain (builds).
# Never touched: ears / nose island / lip swatch (not in the spherical island), texels facing the front camera, the texture alpha (neck mask).
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
import nfill25_common as common; TAG = sys.argv[1]; Q = dict(a.split('=', 1) for a in sys.argv[2:] if '=' in a); f = lambda k, d: float(Q.get(k, d))
import numpy as _np, cv2 as _cv
_pt = f'/home/jade/Documents/vibesong/work/jade_r15/build/{TAG}_tex_final.png'; _bk = _pt.replace('.png', '_prenside27.png')
if os.path.exists(_bk): _cv.imwrite(_pt, _cv.imread(_bk, _cv.IMREAD_UNCHANGED))
else: _cv.imwrite(_bk, _cv.imread(_pt, _cv.IMREAD_UNCHANGED))
common.setup(TAG, globals())
raw = cv2.imread(pt, cv2.IMREAD_UNCHANGED); tex = raw[..., :3].astype(np.float32) / 255.0
def zone():
    cam, B, tgt = cam_of('head_front'); nzf = Ni @ B.cpu().numpy()[2]
    e = S.cls['ear']; ev = np.unique(tri.cpu().numpy()[e].ravel()); ear_top = float(Vn[ev][:, 1].max())
    ear_bot = float(Vn[ev][:, 1].min()); ear_z = float(Vn[ev][:, 2].mean()); Y = Pi[..., 1]; Zc = Pi[..., 2]
    side = (1 - sstep(f('f0', 0.22), f('f1', 0.48), nzf)) * cf
    # sub-zones (the jaw / lower-cheek / under-jaw band belongs to the tone work and is NOT touched): neck side below the lobe and not further forward than fwd m in front of the
    # ear centre (= nfill25's sub-zone) | behind the ear, any height up to the top limit | temple: from the ear top up to top m above it, within tz m of the ear centre in z
    neck = (1 - sstep(ear_bot - 0.004, ear_bot + 0.008, Y)) * (1 - sstep(ear_z + f('fwd', 0.03), ear_z + f('fwd', 0.03) + 0.015, Zc))
    behind = (1 - sstep(ear_z - 0.022, ear_z - 0.010, Zc)); temple = sstep(ear_top - 0.012, ear_top + 0.0, Y) * (1 - sstep(f('tz', 0.045), f('tz', 0.045) + 0.015, np.abs(Zc - ear_z)))
    wz = side * np.clip(neck + behind + temple * f('temple', 1.0), 0, 1) * (1 - sstep(ear_top + f('top', 0.035), ear_top + f('top', 0.035) + 0.02, Y))
    return cv2.GaussianBlur(wz.astype(np.float32), (0, 0), 3) * cf
def solve(tagr):
    acc = np.zeros((H, W, 3), np.float32); wacc = np.zeros((H, W), np.float32); P = T(Pi[cov]); N = T(Ni[cov]); s_, L_ = f('s', 4), f('L', 40); RZ = 2048
    fn = torch.cross(Vb[tri[:, 1]] - Vb[tri[:, 0]], Vb[tri[:, 2]] - Vb[tri[:, 0]], dim=1)
    for v in ('head_profile_l', 'head_profile_r'):
        cam_, B_, tgt = cam_of(v); p3 = T(st['cam_' + v])[3]
        clip, _, _ = project(Vb, cam_, RZ); c = clip.clone(); c[:, 1] = -c[:, 1]; tf = tri[(fn @ B_.T)[:, 2] > 0].int(); rast, _ = dr.rasterize(ctx(), c[None], tf, (RZ, RZ))
        qz = ((Vb - tgt) @ B_.T)[:, 2:3].contiguous(); zb, _ = dr.interpolate(qz[None], rast, tf); zb = torch.where(rast[0, ..., 3] > 0, zb[0, ..., 0], torch.full_like(zb[0, ..., 0], -9.0))
        _, pix, _ = project(P, cam_, 1024); q = (P - tgt) @ B_.T; nview = N @ B_.T; ix = (pix[:, 0] * (RZ / 1024)).long().clamp(0, RZ - 1); iy = (pix[:, 1] * (RZ / 1024)).long().clamp(0, RZ - 1)
        zbias = 0.0006 + 1.5 * (torch.exp(p3) / RZ) * torch.sqrt((1 - nview[:, 2] ** 2).clamp(min=0)) / nview[:, 2].clamp(min=0.05)
        vis = ((q[:, 2] >= zb[iy, ix] - zbias)).cpu().numpy(); nzv = nview[:, 2].cpu().numpy(); pix = pix.cpu().numpy()
        d_ = cv2.resize(cv2.imread(f'{R2}/{v}.png'), (1024, 1024), interpolation=cv2.INTER_AREA); r_ = cv2.resize(cv2.imread(f'{W15}/metric/out/{tagr}/{v}.png'), (1024, 1024))
        M = cv2.erode((cmasks(d_)['skin'] & cmasks(r_)['skin']).astype(np.uint8), np.ones((int(f('er', 7)),) * 2, np.uint8)).astype(np.float32)
        D = lin(d_ / 255.0).astype(np.float32); R = lin(r_ / 255.0).astype(np.float32)
        nb = lambda x, sg: cv2.GaussianBlur(x * M[..., None], (0, 0), sg) / np.maximum(cv2.GaussianBlur(M, (0, 0), sg), 1e-4)[..., None]
        g = (nb(D, s_) / np.maximum(nb(R, s_), 1e-4)) / np.maximum(nb(D, L_) / np.maximum(nb(R, L_), 1e-4), 1e-4)
        bm = cv2.GaussianBlur(M, (0, 0), s_); dh = cv2.distanceTransform(cmasks(d_)['skin'].astype(np.uint8), cv2.DIST_L2, 3); far = sstep(f('h0', 5), f('h1', 14), dh)   # drawn hair-contact shade stays out of the skin: fade in over 5..14 px from the drawn skin edge
        x = np.clip(pix[:, 0].round().astype(int), 0, 1023); y = np.clip(pix[:, 1].round().astype(int), 0, 1023); ins = (pix[:, 0] > 2) & (pix[:, 0] < 1021) & (pix[:, 1] > 2) & (pix[:, 1] < 1021)
        wv = sstep(f('nv0', 0.25), f('nv1', 0.55), nzv) * vis * (M[y, x] > 0.5) * sstep(0.5, 0.9, bm[y, x]) * far[y, x] * ins
        gm = np.zeros((H, W, 3), np.float32); wm = np.zeros((H, W), np.float32); gm[cov] = np.log(np.clip(g[y, x], 0.5, 2.0)) * wv[:, None]; wm[cov] = wv; acc += gm; wacc += wm
        gg = g[y, x][wv > 0.5]; print(f'NSIDE27 solve {v}: texels {int((wv > 0.5).sum())} gain p2 p50 p98 (g) {np.percentile(gg[:, 1], [2, 50, 98]).round(3)}', flush=True)
    wz = zone(); ww = (wz * np.clip(wacc, 0, 1)).astype(np.float32); Gl, dn = nblur(acc / np.maximum(wacc[..., None], 1e-6), ww, f('tsg', 2.0))
    wsoft = cv2.GaussianBlur(ww, (0, 0), f('edge', 6)) * (ww > 0.02)      # fades to no change at the border of what the profiles see
    return np.exp(np.clip(Gl, np.log(f('gmin', 0.8)), np.log(f('gmax', 1.25))) * wsoft[..., None]).astype(np.float32)
def undrawn():
    # u = 1 where NO drawing shows the texel as skin (z-buffer seen test, facing > nv, >= h0..h1 px inside the drawn skin mask): the drawings have hair there, the model's
    # hair (hm7n: no chest locks, shorter side) leaves it bare. Nothing can be re-projected: these texels held stretched / stale paint (pale and dark vertical bands).
    P = T(Pi[cov]); N = T(Ni[cov]); RZ = 2048; seen = np.zeros(len(P), np.float32); fn = torch.cross(Vb[tri[:, 1]] - Vb[tri[:, 0]], Vb[tri[:, 2]] - Vb[tri[:, 0]], dim=1)
    for v in ('head_front', 'head_q34_l', 'head_q34_r', 'head_profile_l', 'head_profile_r', 'head_q34_high', 'head_q34_low'):
        cam_, B_, tgt = cam_of(v); p3 = T(st['cam_' + v])[3]
        clip, _, _ = project(Vb, cam_, RZ); c = clip.clone(); c[:, 1] = -c[:, 1]; tf = tri[(fn @ B_.T)[:, 2] > 0].int(); rast, _ = dr.rasterize(ctx(), c[None], tf, (RZ, RZ))
        qz = ((Vb - tgt) @ B_.T)[:, 2:3].contiguous(); zb, _ = dr.interpolate(qz[None], rast, tf); zb = torch.where(rast[0, ..., 3] > 0, zb[0, ..., 0], torch.full_like(zb[0, ..., 0], -9.0))
        _, pix, _ = project(P, cam_, 1024); q = (P - tgt) @ B_.T; nview = N @ B_.T; ix = (pix[:, 0] * (RZ / 1024)).long().clamp(0, RZ - 1); iy = (pix[:, 1] * (RZ / 1024)).long().clamp(0, RZ - 1)
        zbias = 0.0006 + 1.5 * (torch.exp(p3) / RZ) * torch.sqrt((1 - nview[:, 2] ** 2).clamp(min=0)) / nview[:, 2].clamp(min=0.05)
        vis = ((q[:, 2] >= zb[iy, ix] - zbias)).cpu().numpy(); nzv = nview[:, 2].cpu().numpy(); pix = pix.cpu().numpy()
        d_ = cv2.resize(cv2.imread(f'{R2}/{v}.png'), (1024, 1024), interpolation=cv2.INTER_AREA); dh = cv2.distanceTransform(cmasks(d_)['skin'].astype(np.uint8), cv2.DIST_L2, 3)
        x = np.clip(pix[:, 0].round().astype(int), 0, 1023); y = np.clip(pix[:, 1].round().astype(int), 0, 1023); ins = (pix[:, 0] > 2) & (pix[:, 0] < 1021) & (pix[:, 1] > 2) & (pix[:, 1] < 1021)
        seen = np.maximum(seen, sstep(f('unv0', 0.12), f('unv1', 0.30), nzv) * vis * sstep(f('uh0', 3), f('uh1', 10), dh[y, x]) * ins)
    u = np.zeros((H, W), np.float32); u[cov] = 1 - seen; return u
def fill(tex):
    cam, B, tgt = cam_of('head_front'); nzf = Ni @ B.cpu().numpy()[2]; e = S.cls['ear']; ev = np.unique(tri.cpu().numpy()[e].ravel()); ear_top = float(Vn[ev][:, 1].max()); ny = Ni[..., 1]
    u = undrawn(); L = lab(tex); C = np.hypot(L[..., 1], L[..., 2])
    side = (1 - sstep(f('f0', 0.22), f('f1', 0.48), nzf)) * (1 - sstep(ear_top + f('top', 0.035), ear_top + f('top', 0.035) + 0.02, Pi[..., 1])) * cf
    side = side * np.maximum(sstep(f('lat0', 0.3), f('lat1', 0.55), np.abs(Ni[..., 0])), sstep(-0.1, -0.35, Ni[..., 2]))   # lateral or rear-facing only: the under-chin and the eye sockets are not 'side'
    # ghost zone: the ear keeps its (front-drawing) position, so in the profile drawings the drawn ear sits a few mm lower / further back than the model's: the profile paint left
    # a GHOST LOBE (pale lobe-coloured blob) on the neck under the model's lobe. Texels within gh m below the ear bottom (neck side, not in front of the ear) and behind the ear
    # count as undrawn whatever the views say.
    ear_bot = float(Vn[ev][:, 1].min()); ear_z = float(Vn[ev][:, 2].mean()); Y = Pi[..., 1]; Zc = Pi[..., 2]; gh = f('gh', 0.03)
    ghost = (1 - sstep(ear_bot - 0.002, ear_bot + 0.008, Y)) * sstep(ear_bot - gh - 0.015, ear_bot - gh, Y) * (1 - sstep(ear_z + f('gfwd', 0.012), ear_z + f('gfwd', 0.012) + 0.012, Zc)) * sstep(ear_z - f('gback', 0.035) - 0.012, ear_z - f('gback', 0.035), Zc)
    if gh > 0: u = np.maximum(u, ghost.astype(np.float32) * cf)
    keep = sstep(f('kl0', 20), f('kl1', 32), L[..., 0])                 # scalp-black under the hair stays black (gaps in the hair must read as hair)
    dark = (L[..., 0] < f('lmin', 42)) | (C < f('cmin', 14)); src = cf * (~dark)
    cls = [sstep(-0.35, -0.05, ny), None, 1 - sstep(-0.75, -0.45, ny)]; cls[1] = np.clip(1 - cls[0] - cls[2], 0, 1)   # side/up, transition, down-facing (the under-jaw edge stays geometric)
    def field(w, sg):
        out = np.zeros_like(tex); den = np.zeros(tex.shape[:2], np.float32)
        for c in cls:
            fc, dc = nblur(tex, (w * c).astype(np.float32), sg); ok = (dc > 0.02).astype(np.float32) * c; out += fc * ok[..., None]; den += ok
        glob = fillfrom(tex, w.astype(np.float32), (sg, sg * 2, sg * 4)); return np.where(den[..., None] > 0.05, out / np.maximum(den[..., None], 1e-6), glob)
    F0 = field(src, f('sg', 40)); LF = lab(F0); ok = (np.abs(L[..., 0] - LF[..., 0]) < f('dl', 3.5)) & (np.abs(C - np.hypot(LF[..., 1], LF[..., 2])) < f('dc', 3.5))
    w1 = src * np.where(u < 0.3, 1.0, ok * f('uw', 0.35)) * (1 - (ghost * f('gsrc', 0.85) if gh > 0 else 0)); F1 = field(w1.astype(np.float32), f('sg2', 26)); F1 = nblur(F1.astype(np.float32), cf, f('fsm', 8))[0]   # ghost texels are weak sources; the field itself is low-passed (the multi-scale fallback has steps)
    m = cv2.GaussianBlur((u * side * keep).astype(np.float32), (0, 0), f('feather', 4.0)) * cf * f('famt', 1.0)
    print(f'NSIDE27 fill: undrawn side texels {int(((u > 0.5) & (side > 0.5)).sum())} replaced (m > .5) {int((m > 0.5).sum())}', flush=True)
    return tex * (1 - m[..., None]) + F1 * m[..., None], m
Gf = None; out = tex; mfill = None
if f('fill', 0) > 0: out, mfill = fill(tex)
if f('probe', 0) > 0: out = tex.copy(); out[cov] = out[cov] * np.float32([0.6, 1.0, 0.6]); out[mfill > 0.5] = np.float32([1, 0, 1])   # probe: magenta = replaced by the fill, green tint = rest of the spherical island, untinted = other islands (ear, nose, lips)
if Q.get('solve'):
    Gf = solve(Q['solve'])
    if Q.get('pass2'): Gf = Gf * np.load(Q['pass2'])['gain'].astype(np.float32)
    np.savez_compressed(Q['out'], gain=Gf.astype(np.float16)); print('NSIDE27 gain saved', Q['out'], 'range', float(Gf.min()), float(Gf.max()))
elif Q.get('gain'): Gf = np.load(Q['gain'])['gain'].astype(np.float32)
if Gf is not None: out = srgb(lin(out) * (1 + (Gf - 1) * f('amt', 1.0)))
raw2 = raw.copy(); raw2[..., :3] = (out * 255).clip(0, 255).round().astype(np.uint8); cv2.imwrite(pt, raw2)
ch = (np.abs(raw2[..., :3].astype(int) - raw[..., :3].astype(int)).max(2) > 2)
print(f'NSIDE27 {TAG} changed texels {int(ch.sum())} channels {raw.shape[2]}')
if Q.get('dbg'): cv2.imwrite(f'{W15}/tmp/r27_neck/texdiff_{TAG}.jpg', cv2.resize(np.hstack([raw[..., :3], raw2[..., :3], (np.clip(((Gf if Gf is not None else np.ones_like(tex)) - 1) * 2 + 0.5, 0, 1) * 255).astype(np.uint8), np.dstack([(mfill if mfill is not None else cf * 0) * 255] * 3).astype(np.uint8)]), None, fx=0.4, fy=0.4))
