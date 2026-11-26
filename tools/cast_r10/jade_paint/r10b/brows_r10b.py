#!/usr/bin/env python3
"""r10b Jade: one set of brows (PAINT ONLY, occupancy asserted unchanged).
brows_r10b.py <in rawgrid npz> <out npz> [crease_k] [brow_k]
The native Hunyuan bake has brow (y 473-476) + a brown upper-lid crease band (y 469-471) that reads as a 2nd brow.
Crease band -> blended toward local skin (k=crease_k), lash line / iris (darker than L_KEEP) untouched; brow lightly
deepened toward soft-black hair tone (k=brow_k) so it reads as the one brow. 520 P1 grid indices, front shell 2 deep."""
import sys, json
import numpy as np
src, dst = sys.argv[1:3]
ck = float(sys.argv[3]) if len(sys.argv) > 3 else 0.75
bk = float(sys.argv[4]) if len(sys.argv) > 4 else 0.3
z = np.load(src); occ = z['occ']; rgb = z['rgb'].astype(float)
Z = occ.shape[2]; zf = Z - 1 - np.argmax(occ[:, :, ::-1], axis=2)
EYES = {'her_right': (74, 87), 'her_left': (91, 105)}     # x ranges (front view: her right = low x)
L_KEEP = 75          # mean rgb below this = lash / iris / hair -> never touched
HAIR = np.array([38, 33, 32.])
rep = {}


def mean(c):
    return c.mean(-1)


# skin reference: cheek band under the eyes
sk = [rgb[x, y, zf[x, y]] for x in range(80, 100) for y in range(458, 462)]
sk = np.array([c for c in sk if mean(c) > 190])
SKIN = np.median(sk, 0)
rep['skin'] = SKIN.round().tolist()
n_c = n_b = 0
for name, (xa, xb) in EYES.items():
    for x in range(xa, xb + 1):
        for d in range(2):
            for y in range(469, 472):            # crease band
                zz = zf[x, y] - d
                if not occ[x, y, zz]:
                    continue
                c = rgb[x, y, zz]
                if mean(c) < L_KEEP or mean(c) > 200 or (c[0] - c[2]) < 8:   # lash/hair, already skin, neutral hair
                    continue
                rgb[x, y, zz] = c + ck * (SKIN - c); n_c += 1
            for y in range(473, 477):            # brow
                zz = zf[x, y] - d
                if not occ[x, y, zz]:
                    continue
                c = rgb[x, y, zz]
                if 45 < mean(c) < 150:
                    rgb[x, y, zz] = c + bk * (HAIR - c); n_b += 1
rep.update(crease_voxels=n_c, brow_voxels=n_b, crease_k=ck, brow_k=bk)
out = np.clip(np.round(rgb), 0, 255).astype(np.uint8)
ch = np.argwhere((out != z['rgb']).any(-1) & occ)
assert ch[:, 1].min() >= 469 and ch[:, 1].max() <= 476
np.savez_compressed(dst, **{k: z[k] for k in z.files if k != 'rgb'}, rgb=out)
print(json.dumps(rep))
