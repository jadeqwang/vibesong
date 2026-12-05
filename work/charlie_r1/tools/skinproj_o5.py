# skinproj_o5.py (Opus cover 5, 2026-12-05): multi-view ratio repaint of the MAIN skin texture inside screen boxes, via the coarse+fine UV-coded probe.
#  python tools/skinproj_o5.py SRCRENDER INTEX OUTTEX boxes=VIEW:x0,y0,x1,y1[;VIEW:...] [also=VIEW,VIEW] [w=VIEW:wt,...] [s=1] [clip=.5] [sig=3] [skinonly=1]
#  probes: tmp/o5/sp_c (R=u,G=row of 4096 tex, B=0) and tmp/o5/sp_f (64-texel period). Texels seen inside the boxes get
#  tex *= exp(mean log(drawing/render)) (linear light, view-weighted, gaussian-splatted in UV space, only where drawing+render are skin).
#  tgt=med:K -> target is the render median-filtered (KxK): erases thin lines/specks (use skinonly=0).
#  'also' views contribute only to texels already selected by the boxes.
import sys, cv2, numpy as np
a = sys.argv; srcr, intex, outtex = a[1:4]; o = dict(x.split('=', 1) for x in a[4:])
boxes = {k: tuple(map(int, v.split(','))) for k, v in (b.split(':') for b in o['boxes'].split(';'))}
also = [v for v in o.get('also', '').split(',') if v]; wt = {k: float(v) for k, v in (b.split(':') for b in o.get('w', '').split(',') if b)}
S = float(o.get('s', 1)); CL = float(o.get('clip', .5)); SIG = float(o.get('sig', 3)); N, P = 4096, 64
lin = lambda x: np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)
srgb = lambda x: np.where(x <= 0.0031308, x * 12.92, 1.055 * np.clip(x, 1e-6, None) ** (1 / 2.4) - 0.055)
def decode(v):
    c = cv2.imread(f'tmp/o5/sp_c/{v}.png')[:, :, ::-1].astype(np.float32); f = cv2.imread(f'tmp/o5/sp_f/{v}.png')[:, :, ::-1].astype(np.float32)
    m = (c[:, :, 2] < 4) & (f[:, :, 2] < 4) & (c[:, :, :2].sum(2) > 0)
    uc, vc = c[:, :, 0] / 255 * N, c[:, :, 1] / 255 * N; uf, vf = f[:, :, 0] / 255 * P, f[:, :, 1] / 255 * P
    U = np.round((uc - uf) / P) * P + uf; V = np.round((vc - vf) / P) * P + vf
    m &= (np.abs(uc - U) < 12) & (np.abs(vc - V) < 12) & (uf > 1) & (uf < P - 1) & (vf > 1) & (vf < P - 1)
    return m, U, V
acc = np.zeros((N, N, 3), np.float32); ws = np.zeros((N, N), np.float32); sel = np.zeros((N, N), np.uint8)
for pas, vs in ((0, list(boxes)), (1, also)):
    for v in vs:
        m, U, V = decode(v); ren = cv2.imread(f'{srcr}/{v}.png').astype(np.float32) / 255; ref = cv2.imread(f'tmp/o5/ref_{v}.png').astype(np.float32) / 255 if o.get('tgt', 'ref') == 'ref' else cv2.medianBlur(cv2.imread(f'{srcr}/{v}.png'), int(o['tgt'][4:])).astype(np.float32) / 255
        if o.get('skinonly', '1') == '1': m &= np.load(f'metric/ref/{v}_masks.npz')['skin']
        if pas == 0:
            x0, y0, x1, y1 = boxes[v]; bm = np.zeros_like(m); bm[y0:y1, x0:x1] = True; m &= bm
        ys, xs = np.nonzero(m); iu = np.clip(U[m].astype(int), 0, N - 1); iv = np.clip(V[m].astype(int), 0, N - 1)
        if pas == 1: k = sel[iv, iu] > 0; ys, xs, iu, iv = ys[k], xs[k], iu[k], iv[k]
        r = np.clip(np.log((lin(ref[ys, xs]) + 2e-3) / (lin(ren[ys, xs]) + 2e-3)), -3 * CL, 3 * CL); w = wt.get(v, 1.0)
        np.add.at(acc, (iv, iu), r * w); np.add.at(ws, (iv, iu), w)
        if pas == 0: sel[iv, iu] = 1
        print(v, 'px', len(ys), 'mean logr', r.mean(0).round(3), flush=True)
k = int(SIG * 4) | 1
num = cv2.GaussianBlur(acc, (k, k), SIG); den = cv2.GaussianBlur(ws, (k, k), SIG)
selm = cv2.dilate(sel, np.ones((5, 5), np.uint8)) > 0
corr = np.where((den > 0.05)[..., None] & selm[..., None], num / np.maximum(den, 1e-6)[..., None], 0)
# feather the region edge
fe = cv2.GaussianBlur(selm.astype(np.float32), (k, k), SIG); corr *= np.clip(fe * 2, 0, 1)[..., None] * (den > 0.05)[..., None]
corr = np.clip(corr, -CL, CL) * S
t = cv2.imread(intex).astype(np.float32) / 255; out = srgb(np.clip(lin(t) * np.exp(corr), 0, 1))
cv2.imwrite(outtex, np.clip(out * 255 + .5, 0, 255).astype(np.uint8)); print('wrote', outtex, 'texels', int(selm.sum()), 'mean |corr|', np.abs(corr[selm]).mean().round(3))
