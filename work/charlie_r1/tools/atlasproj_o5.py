# atlasproj_o5.py (Opus cover 5, 2026-12-05): repaint the nose/lip UV-tile atlases from the drawings via the UV-coded probe.
#  python tools/atlasproj_o5.py PROBETAG SRCRENDER OUTPFX [nose=IN.png] [lip=IN.png] [views=head_front,head_q34_l,head_q34_r] [w=1,.7,.7] [s=1] [clip=.35] [blur=1.5] [only=]
#  PROBETAG: tmp/o5/probe_c|probe_f renders (coarse R=u,G=row; fine = within-32px-tile coords; B=255 nose atlas, 128 lip atlas).
#  tgt=med:K: target = KxK median of the render (erases thin wisps/specks); boxes=VIEW:x0,y0,x1,y1;... limits pixels; atl=nose|lip limits atlases.
#  Per render pixel: texel <- ratio drawing/render (multiplicative correction, log-averaged over views, splatted), tile gutters re-replicated.
import sys, cv2, numpy as np
from scipy.ndimage import gaussian_filter
a = sys.argv; probe, srcr, outp = a[1:4]; o = dict(x.split('=') for x in a[4:])
views = o.get('views', 'head_front,head_q34_l,head_q34_r').split(','); ws = [float(x) for x in o.get('w', '1,.7,.7').split(',')]
S = float(o.get('s', 1)); CL = float(o.get('clip', .35)); BL = float(o.get('blur', 1.5)); only = o.get('only', '')
atl = {'nose': (255, o.get('nose', 'tex_opus3/nose_g4.png')), 'lip': (128, o.get('lip', 'tex_opus3/lip_g4.png'))}
N, T, G = 1024, 32, 4
lin = lambda x: np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)
srgb = lambda x: np.where(x <= 0.0031308, x * 12.92, 1.055 * np.clip(x, 1e-6, None) ** (1 / 2.4) - 0.055)
for nm, (bv, path) in atl.items():
    if o.get('atl', nm) != nm: continue
    A = cv2.imread(path).astype(np.float32) / 255; occ = A.reshape(32, T, 32, T, 3).max(axis=(1, 3, 4)) > 0
    acc = np.zeros((N, N, 3), np.float32); wsum = np.zeros((N, N), np.float32)
    for v, wv in zip(views, ws):
        c = cv2.imread(f'tmp/o5/{probe}_c/{v}.png')[:, :, ::-1].astype(np.float32); f = cv2.imread(f'tmp/o5/{probe}_f/{v}.png')[:, :, ::-1].astype(np.float32)
        ref = (cv2.imread(f'tmp/o5/ref_{v}.png') if o.get('tgt', 'ref') == 'ref' else cv2.medianBlur(cv2.imread(f'{srcr}/{v}.png'), int(o['tgt'][4:]))).astype(np.float32) / 255; ren = cv2.imread(f'{srcr}/{v}.png').astype(np.float32) / 255
        m = (np.abs(c[:, :, 2] - bv) < 5)
        if 'boxes' in o:
            bx = dict((k, tuple(map(int, q.split(',')))) for k, q in (b.split(':') for b in o['boxes'].split(';'))); bm = np.zeros(c.shape[:2], bool)
            if v in bx: x0, y0, x1, y1 = bx[v]; bm[y0:y1, x0:x1] = True
            m = m & bm & (np.abs(f[:, :, 2] - bv) < 5)
        # reject pixels at material/tile borders: probe neighbours must agree
        uc, vc = c[:, :, 0] / 255 * N, c[:, :, 1] / 255 * N; uf, vf = f[:, :, 0] / 255 * T, f[:, :, 1] / 255 * T
        tu = np.round((uc - uf) / T); tv = np.round((vc - vf) / T); du = np.abs(uc - (tu * T + uf)); dv = np.abs(vc - (tv * T + vf))
        m &= (du < 6) & (dv < 6) & (uf > 2) & (uf < 30) & (vf > 2) & (vf < 30)
        ys, xs = np.nonzero(m); U = (tu[m] * T + uf[m]); V = (tv[m] * T + vf[m]); ti = np.clip(tu[m].astype(int), 0, 31); tj = np.clip(tv[m].astype(int), 0, 31)
        k = occ[tj, ti]; ys, xs, U, V = ys[k], xs[k], U[k], V[k]
        r = np.log(np.clip(lin(ref[ys, xs]) + 1e-3, 1e-3, None) / np.clip(lin(ren[ys, xs]) + 1e-3, 1e-3, None)); r = np.clip(r, -CL * 3, CL * 3)
        iu = np.clip(U.astype(int), 0, N - 1); iv = np.clip(V.astype(int), 0, N - 1)
        np.add.at(acc, (iv, iu), r * wv); np.add.at(wsum, (iv, iu), wv)
        print(nm, v, 'px', len(ys), 'mean |logr|', np.abs(r).mean().round(3), flush=True)
    # per-tile normalised blur of the correction (stays inside each tile's inner area)
    out = A.copy(); corr = np.zeros_like(acc)
    for j in range(32):
        for i in range(32):
            if not occ[j, i]: continue
            sl = np.s_[j * T + G:(j + 1) * T - G, i * T + G:(i + 1) * T - G]
            w = wsum[sl]
            if w.sum() < 1e-6: continue
            num = gaussian_filter(acc[sl], (BL, BL, 0), mode='nearest'); den = gaussian_filter(w, BL, mode='nearest')
            cc = num / np.maximum(den, 1e-6)[..., None]
            # unobserved texels: fall back to the tile mean correction
            tm = acc[sl].sum((0, 1)) / w.sum() * float(o.get('fb', 1)); cc = np.where((den > 0.02)[..., None], cc, tm)
            corr[sl] = cc
    corr = np.clip(corr, -CL, CL) * S
    if only:   # restrict to texels the probe lists in a mask image (white = edit)
        mk = cv2.imread(only.replace('NAME', nm), 0); corr *= (mk > 127)[..., None] if mk is not None else 0
    out = srgb(np.clip(lin(A) * np.exp(corr), 0, 1))
    for j in range(32):
        for i in range(32):
            if not occ[j, i]: continue
            y0, x0 = j * T, i * T; inner = out[y0 + G:y0 + T - G, x0 + G:x0 + T - G]
            out[y0:y0 + T, x0:x0 + T] = cv2.copyMakeBorder(inner, G, G, G, G, cv2.BORDER_REPLICATE)
    cv2.imwrite(f'{outp}_{nm}.png', np.clip(out * 255 + .5, 0, 255).astype(np.uint8)); print('wrote', f'{outp}_{nm}.png', 'mean |corr|', np.abs(corr[wsum > 0]).mean().round(3))
