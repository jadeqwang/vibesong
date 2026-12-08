"""Cut the boot shaft that is hidden inside the jeans (xcc28+): the jeans hem sits OVER below the shaft top (jeansover); in shot poses
the shaft top (dark collar, pull tab) poked out at the heel. Boot faces whose verts all lie above (jeans hem top + KEEP) are removed,
per foot. usage: bootcut.py IN.npz OUT.npz [KEEP=0.015]"""
import sys, numpy as np
src, dst = sys.argv[1:3]; KEEP = float(sys.argv[3]) if len(sys.argv) > 3 else 0.015
Z = dict(np.load(src)); V = Z['boots_work/V']; F = Z['boots_work/F']; J = Z['suit04_jeans/V']
keep = np.ones(len(F), bool)
for sd in (-1, 1):
    lg = J[np.sign(J[:, 0]) == sd]; yh = np.percentile(lg[:, 1], 1.0)      # jeans hem bottom on that leg
    # hem band top: the compressed band is ~1.2 cm; cut above band top + KEEP
    cut = yh + 0.012 + KEEP
    fm = (np.sign(V[F].mean(1)[:, 0]) == sd) & (V[F][:, :, 1].min(1) > cut); keep &= ~fm
    print('BOOTCUT side', sd, 'jeans hem %.3f cut above %.3f faces removed %d' % (yh, cut, int(fm.sum())))
Z['boots_work/F'] = F[keep]
if 'boots_work/FT' in Z: Z['boots_work/FT'] = Z['boots_work/FT'][keep]
np.savez(dst, **Z)
