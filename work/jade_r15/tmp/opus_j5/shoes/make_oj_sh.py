"""oj_sh: Jade sneakers closer to the turnaround (whiter upper + midsole, sole flush with the upper, rounded toe).
usage: make_oj_sh.py IN.glb OUT.glb [--no-color] [--no-toe] [--toe K] [--sole-in] [--lugs]
Default (= oj_sh): colour lift + toe box height x0.7 over the front of the shoe. --sole-in / --lugs measured no win (off).
Touches only meshes 'JadeShoes2' / 'JadeShoeSole' (POSITION of the sole, same vertex count, skin kept) and images
'JadeShoes2_tex' / 'JadeShoeSole_tex'. Everything else stays byte-identical (Splice appends new data).
Applies to any GLB carrying aj12's shoes: all edits are computed from the shoe data found in IN.glb."""
import sys, numpy as np, cv2
sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tmp/opus_j5')
from splice import Splice, png_bytes, decode

args = [a for a in sys.argv[1:] if not a.startswith('--')]
flags = {a for a in sys.argv[1:] if a.startswith('--')}
IN, OUT = [a for a in args if a.endswith('.glb')][:2]
s = Splice(IN)

# ---------- colour: lift the pale parts toward the drawing's warm white, keep dark accents ----------
# gains measured on aj12 renders: drawing upper BGR med (197,200,208) vs aj12 (167,173,182);
# drawing pale sole (203,206,214) vs aj12 (178,184,194). Render ~ texture * 1.05-1.08 under aj_look.
UPPER_GAIN = np.array([197 / 167, 200 / 173, 208 / 182])
SOLE_GAIN = np.array([203 / 178, 206 / 184, 214 / 194])


def lift(t, gain, lo=95., hi=140.):
    t = t.astype(np.float32); lum = t.mean(2, keepdims=True)
    w = np.clip((lum - lo) / (hi - lo), 0, 1)          # dark accents/eyestay/outsole keep their value
    return np.clip(t * (1 + w * (gain - 1)), 0, 255).astype(np.uint8)


if '--no-color' not in flags:
    up = decode(s.image_bytes('JadeShoes2_tex'))[..., :3]
    s.replace_image('JadeShoes2_tex', png_bytes(lift(up, UPPER_GAIN)))
    so = decode(s.image_bytes('JadeShoeSole_tex'))[..., :3]
    so2 = lift(so, SOLE_GAIN)
    if '--lugs' in flags:
        so2 = so2.copy(); dark = so.mean(2) < 80
        so2[dark] = [24, 24, 26]                         # drawing outsole is near-black (20,21,21)
    s.replace_image('JadeShoeSole_tex', png_bytes(so2))

# ---------- shape: pull the sole ring in so it sits ~2 mm proud of the upper; rounder lower edge ----------
if '--sole-in' in flags:   # measured: loses IoU in all views -> off by default
    P = s.attr('JadeShoeSole', 'POSITION').astype(np.float64)
    UV = s.attr('JadeShoeSole', 'TEXCOORD_0')
    S = s.attr('JadeShoes2', 'POSITION').astype(np.float64)
    Q = P.copy()
    PROUD, NB = 0.002, 72
    for side in (-1, 1):
        sm = np.sign(P[:, 0]) == side
        um = (np.sign(S[:, 0]) == side) & (S[:, 1] > P[sm, 1].min() + .02) & (S[:, 1] < P[sm, 1].max() + .012)
        c = np.array([(P[sm, 0].min() + P[sm, 0].max()) / 2, (P[sm, 2].min() + P[sm, 2].max()) / 2])
        # convex envelope of the upper (fills the scan's pinched medial arch), densely resampled
        hull = cv2.convexHull((S[um][:, [0, 2]] * 1e5).astype(np.float32))[:, 0] / 1e5
        t = np.linspace(0, 1, 40, endpoint=False)[:, None, None]
        dense = (hull[None] * (1 - t) + np.roll(hull, -1, 0)[None] * t).reshape(-1, 2)
        du = dense - c; au = np.arctan2(du[:, 1], du[:, 0]); ru = np.hypot(*du.T)
        bins = ((au + np.pi) / (2 * np.pi) * NB).astype(int) % NB
        rmax = np.zeros(NB)
        for b in range(NB):
            if (bins == b).any(): rmax[b] = ru[bins == b].max()
        # fill empty bins + smooth circularly
        ok = rmax > 0; idx = np.arange(NB)
        rmax = np.interp(idx, idx[ok], rmax[ok], period=NB)
        k = np.array([1, 2, 3, 2, 1.]); k /= k.sum()
        rmax = np.convolve(np.r_[rmax[-2:], rmax, rmax[:2]], k, 'valid')
        dp = P[sm][:, [0, 2]] - c; ap = np.arctan2(dp[:, 1], dp[:, 0]); rp = np.hypot(*dp.T)
        tgt = np.interp((ap + np.pi) / (2 * np.pi) * NB - .5, np.arange(NB), rmax, period=NB) + PROUD
        # v (texture row) 0.1 = top ring ... 1.0 = bottom ring; round the lower edge in by up to 4 mm
        v = UV[sm, 1]
        tb = np.clip((v - .80) / .20, 0, 1)
        tgt = tgt - .004 * tb ** 2
        newr = np.where(rp > 1e-6, np.minimum(rp, tgt), rp)    # only ever pull in
        sc = np.where(rp > 1e-6, newr / np.maximum(rp, 1e-9), 1)
        Q[np.where(sm)[0], 0] = c[0] + dp[:, 0] * sc
        Q[np.where(sm)[0], 2] = c[1] + dp[:, 1] * sc
    s.put_attr('JadeShoeSole', 'POSITION', Q.astype(np.float32))
    a = s.J['accessors'][s.prim('JadeShoeSole')['attributes']['POSITION']]
    a['min'] = [float(x) for x in Q.min(0)]; a['max'] = [float(x) for x in Q.max(0)]
    print('sole xz pulled in: mean %.4f max %.4f; y min %.4f -> %.4f' % (
        np.hypot(*(Q - P)[:, [0, 2]].T).mean(), np.hypot(*(Q - P)[:, [0, 2]].T).max(), P[:, 1].min(), Q[:, 1].min()))

# ---------- toe box: lower the upper's height above the sole top in front of the instep ----------
if '--no-toe' not in flags:
    from scipy.spatial import cKDTree
    P = s.attr('JadeShoeSole', 'POSITION').astype(np.float64); UVs = s.attr('JadeShoeSole', 'TEXCOORD_0')
    S = s.attr('JadeShoes2', 'POSITION').astype(np.float64); S2 = S.copy()
    top = np.abs(UVs[:, 1] - UVs[:, 1][UVs[:, 1] > .06].min()) < 1e-3          # top ring of the sole
    K = float(sys.argv[sys.argv.index('--toe') + 1]) if '--toe' in sys.argv else .70
    for side in (-1, 1):
        sm = np.sign(S[:, 0]) == side; tm = top & (np.sign(P[:, 0]) == side)
        z0, z1 = P[tm, 2].min(), P[tm, 2].max()
        f = np.clip((S[sm, 2] - (z0 + .45 * (z1 - z0))) / (.25 * (z1 - z0)), 0, 1)   # 0 behind mid-foot -> 1 at front 30%
        f = f * f * (3 - 2 * f)
        _, j = cKDTree(P[tm][:, [0, 2]]).query(S[sm][:, [0, 2]]); yb = P[tm][j, 1]
        k = 1 - (1 - K) * f
        y = S[sm, 1]; S2[np.where(sm)[0], 1] = np.where(y > yb, yb + (y - yb) * k, y)
    s.put_attr('JadeShoes2', 'POSITION', S2.astype(np.float32))
    a = s.J['accessors'][s.prim('JadeShoes2')['attributes']['POSITION']]
    a['min'] = [float(x) for x in S2.min(0)]; a['max'] = [float(x) for x in S2.max(0)]
    print('toe box lowered: max %.4f' % np.abs(S2 - S)[:, 1].max())
s.save(OUT)
print('wrote', OUT)
