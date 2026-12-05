# jawtexfit.py TAG [iters=300 lr=.01 tv=.02 res=1024] : r4. Texture-only differentiable-render solve of the jaw/neck uv island (JAWUV) on the CURRENT geometry:
# the island texels (initialised by jawpaint.py) are optimised so the SH-shaded render (same model as the Godot skin shader) matches every drawing that
# sees them (front, 3/4 L/R/low/high, both profiles; equal weight per view; only pixels that are skin in the drawing and island in the render), with a
# smoothness term. Fixes what single-view de-lighting cannot: the profile under-jaw shadow vs the front's lit neck are one albedo + the shading model.
# Edits TAG_tex_final.png (island rectangle only). Debug log/jawtexfit_TAG.jpg (ref | before | after per view, lower face).
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
from fitlib import *
import fitlib
TAG = sys.argv[1]; Aa = dict(a.split('=') for a in sys.argv[2:] if '=' in a); g = lambda k, d: type(d)(Aa.get(k, d))
assert os.environ.get('JAWUV'), 'needs JAWUV=1'
VIEWS = g('views', 'head_front,head_q34_l,head_q34_r,head_q34_low,head_q34_high,head_profile_l,head_profile_r').split(',')
st = dict(np.load(f'{W15}/build/{TAG}_fit.npz')); S = Scene(f'{W15}/build/r13d_base.npz'); b = S.D['Body']
jz = torch.as_tensor(np.r_[jaw_zone_tris(b), np.zeros(len(S.D['Eyes']['tri']), bool)], device=DEV); Vb = T(st['Vb']); sh = T(st['sh']); ec = T(st['ec']); es = T(st['es'])
pt = f'{W15}/build/{TAG}_tex_final.png'; tex0 = cv2.imread(pt); H, W = tex0.shape[:2]
etex = T(cv2.imread(f'{W15}/build/{TAG}_etex_final.png')[::-1, :, ::-1].copy() / 255.0)
u0, v0, du, dv = fitlib.JAW_ISL; r0 = int(H * (1 - v0 - dv)) - 12; r1 = int(H * (1 - v0)) + 12; c0 = int(W * u0) - 12; c1 = int(W * (u0 + du)) + 12
base = T(tex0[::-1, :, ::-1].copy() / 255.0)   # flipped: row 0 = v 0
fr0, fr1 = H - r1, H - r0   # rect rows in the flipped texture
crop = base[fr0:fr1, c0:c1].clone().requires_grad_(True); opt = torch.optim.Adam([crop], lr=g('lr', 0.01)); res = g('res', 1024)
data = []
for v in VIEWS:
    p = T(st['cam_' + v]); B = cam_basis(p[0], p[1], p[2]); tgt = T(st['camt_' + v]) + p[4] * B[0] + p[5] * B[1]; cam = dict(yaw=p[0], pitch=p[1], roll=p[2], size=torch.exp(p[3]), target=tgt)
    t = target(v); okm = cv2.erode(t['face'].astype(np.uint8), np.ones((7, 7), np.uint8)) & (cv2.dilate((t['other'] | t['masks']['dark']).astype(np.uint8), np.ones((11, 11), np.uint8)) == 0)
    data.append((v, cam, T(okm.astype(np.float32)), t['img'], S.eyes(ec, es, T(st['gaze_' + v]))))
def tex_full(): tx = base.clone(); tx[fr0:fr1, c0:c1] = crop.clamp(0, 1); return tx
with torch.no_grad(): before = [S.render(Vb, ve, cam, base, etex, sh, res)[0].cpu().numpy() for v, cam, ok, img, ve in data]
masks = []
with torch.no_grad():
    for v, cam, ok, img, ve in data:
        _, _, _, aux = S.render(Vb, ve, cam, base, etex, sh, res); tid = aux['rast'][0, ..., 3].long() - 1; isl = (tid >= 0) & jz[tid.clamp(min=0)] if True else None
        m = ok * isl.float() * aux['cov']; masks.append(m); print(f'JAWTEXFIT {v:16s} island px {int(m.sum())}', flush=True)
for it in range(g('iters', 300)):
    opt.zero_grad(); tx = tex_full(); lp = 0
    for (v, cam, ok, img, ve), m in zip(data, masks):
        if m.sum() < 50: continue
        col = S.render(Vb, ve, cam, tx, etex, sh, res)[0]; lp = lp + ((col - img).abs().sum(-1) * m).sum() / m.sum()
    c = crop; tv = ((c[1:] - c[:-1]) ** 2).mean() + ((c[:, 1:] - c[:, :-1]) ** 2).mean()
    loss = lp / len(data) + g('tv', 0.02) * tv * 1e3; loss.backward(); opt.step()
    if it % 50 == 0 or it == g('iters', 300) - 1: print(f'JAWTEXFIT it {it} photo {float(lp) / len(data):.4f} tv {float(tv):.6f}', flush=True)
with torch.no_grad():
    tx = tex_full(); after = [S.render(Vb, ve, cam, tx, etex, sh, res)[0].cpu().numpy() for v, cam, ok, img, ve in data]
    out = (tx.cpu().numpy()[::-1, :, ::-1] * 255).clip(0, 255).astype(np.uint8)
    # only the island texels (+ its pad) change: keep the rest of the file byte-identical
    t2 = tex0.copy(); t2[r0:r1, c0:c1] = out[r0:r1, c0:c1]; cv2.imwrite(pt, t2)
tiles = []
for (v, cam, ok, img, ve), bf, af in zip(data, before, after):
    sl = (slice(520, 800), slice(300, 720)); tiles.append(np.hstack([(img.cpu().numpy()[sl] * 255), bf[sl] * 255, af[sl] * 255])[..., ::-1].astype(np.uint8))
cv2.imwrite(f'{W15}/log/jawtexfit_{TAG}.jpg', cv2.resize(np.vstack(tiles), None, fx=0.6, fy=0.6), [cv2.IMWRITE_JPEG_QUALITY, 88]); print('JAWTEXFIT wrote', pt)
